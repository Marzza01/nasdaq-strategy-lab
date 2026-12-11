// NinjaTrader 8 indicator source. Import/compile only after data permission is confirmed.
// No account, orders, or network calls. UTC chart time and DoNotMerge are required.
using System;
using System.Globalization;
using System.IO;
using System.Text;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Indicators
{
    public class FedeClosedBarExport : Indicator
    {
        [NinjaScriptProperty]
        public string OutputFolder { get; set; }
        [NinjaScriptProperty]
        public bool AuthorizedLocalExport { get; set; }
        [NinjaScriptProperty]
        public bool ChartTimeIsUtc { get; set; }
        [NinjaScriptProperty]
        public string FirstCloseUtc { get; set; }
        [NinjaScriptProperty]
        public string LastCloseUtc { get; set; }
        private DateTime firstClose, lastClose;
        private bool failed;
        private string contract;
        private string root;
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "FedeClosedBarExport";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
                IsSuspendedWhileInactive = false;
                OutputFolder = "";
                AuthorizedLocalExport = false;
                ChartTimeIsUtc = false;
                FirstCloseUtc = "";
                LastCloseUtc = "";
            }
            else if (State == State.DataLoaded && AuthorizedLocalExport)
            {
                try
                {
                    if (!ChartTimeIsUtc || String.IsNullOrWhiteSpace(OutputFolder)
                        || !Path.IsPathRooted(OutputFolder) || !Directory.Exists(OutputFolder))
                        throw new InvalidOperationException("Existing private folder and UTC chart required");
                    root = Path.GetFullPath(OutputFolder);
                    firstClose = DateTime.ParseExact(FirstCloseUtc, "yyyyMMdd'T'HHmmss'Z'", CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal);
                    lastClose = DateTime.ParseExact(LastCloseUtc, "yyyyMMdd'T'HHmmss'Z'", CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal);
                    if (firstClose.Second % 30 != 0 || lastClose - firstClose != TimeSpan.FromSeconds(419 * 30))
                        throw new InvalidOperationException("One exact 420-bar capture window required");
                    if (BarsPeriod.BarsPeriodType != BarsPeriodType.Second || BarsPeriod.Value != 30
                        || TickSize != 0.25 || Instrument.MasterInstrument.MergePolicy.ToString() != "DoNotMerge")
                        throw new InvalidOperationException("Use dated MNQ, 30 seconds, DoNotMerge");
                    string name = Instrument.FullName;
                    if (name.Length != 9 || !name.StartsWith("MNQ ", StringComparison.Ordinal))
                        throw new InvalidOperationException("Dated MNQ contract required");
                    int month = Int32.Parse(name.Substring(4,2), CultureInfo.InvariantCulture);
                    int year = 2000 + Int32.Parse(name.Substring(7,2), CultureInfo.InvariantCulture);
                    string m = month == 3 ? "H" : month == 6 ? "M" : month == 9 ? "U" : month == 12 ? "Z" : "";
                    if (name[6] != '-' || m == "" || year < 2026 || year > 2028)
                        throw new InvalidOperationException("Invalid contract");
                    contract = "MNQ" + m + year.ToString(CultureInfo.InvariantCulture);
                }
                catch (Exception ex) { Fault(ex); }
            }
        }
        private long Ticks(double price)
        {
            double n = price * 4;
            if (Double.IsNaN(n) || Double.IsInfinity(n) || n <= 0 || n != Math.Truncate(n))
                throw new InvalidOperationException("Invalid quarter-point price");
            return checked((long)n);
        }
        private void Fault(Exception ex)
        {
            failed = true;
            Print("Fede exporter stopped: " + ex.GetType().Name);
            if (root != null)
            {
                try { File.WriteAllText(Path.Combine(root,"FAULT"),"exporter_halted"); }
                catch { }
            }
        }
        protected override void OnBarUpdate()
        {
            if (!AuthorizedLocalExport || failed || contract == null || BarsInProgress != 0
                || (State != State.Historical && State != State.Realtime)) return;
            try
            {
                // User must independently verify the platform chart timezone is UTC.
                DateTime close = DateTime.SpecifyKind(Time[0], DateTimeKind.Utc);
                if (close < firstClose || close > lastClose || close > DateTime.UtcNow) return;
                if (close.Ticks % TimeSpan.TicksPerSecond != 0 || close.Second % 30 != 0)
                    throw new InvalidOperationException("Off-grid bar close");
                double v = Volume[0];
                if (v <= 0 || v != Math.Truncate(v)) throw new InvalidOperationException("Invalid volume");
                string key = close.ToString("yyyyMMdd'T'HHmmss'Z'", CultureInfo.InvariantCulture);
                string stem = Path.Combine(root,contract + "_" + key);
                string content = String.Join(",", new string[] {contract, key,
                    Ticks(Open[0]).ToString(CultureInfo.InvariantCulture), Ticks(High[0]).ToString(CultureInfo.InvariantCulture),
                    Ticks(Low[0]).ToString(CultureInfo.InvariantCulture), Ticks(Close[0]).ToString(CultureInfo.InvariantCulture),
                    checked((long)v).ToString(CultureInfo.InvariantCulture) });
                // Historical and realtime callbacks have distinct provenance. Never overwrite a conflicting bar.
                string target = stem + (State == State.Realtime ? ".realtime.bar" : ".historical.bar");
                string other = stem + (State == State.Realtime ? ".historical.bar" : ".realtime.bar");
                if (File.Exists(other) && File.ReadAllText(other) != content) throw new InvalidOperationException("Conflicting bar");
                if (File.Exists(target))
                {
                    if (File.ReadAllText(target) != content) throw new InvalidOperationException("Conflicting bar");
                    return;
                }
                string temp = target + "." + Guid.NewGuid().ToString("N") + ".tmp";
                try
                {
                    File.WriteAllText(temp, content, new UTF8Encoding(false));
                    File.Move(temp,target);
                }
                finally { if (File.Exists(temp)) File.Delete(temp); }
            }
            catch (Exception ex) { Fault(ex); }
        }
    }
}
