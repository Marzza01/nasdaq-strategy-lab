// Experimental first_ny_gap_0930_0945_until_1000_v1. Chart display only.
using System;
using NinjaTrader.Data;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Indicators
{
    public class FedeOpeningWatch : Indicator
    {
        private TimeZoneInfo chartZone;
        private TimeZoneInfo newYork;
        private DateTime completedDay;
        private string completedSummary;

        [NinjaScriptProperty]
        public string ChartTimeZoneId { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "FedeOpeningWatch";
                Description = "Primera zona de MNQ. Deje ChartTimeZoneId vacío para usar la hora de NinjaTrader.";
                Calculate = Calculate.OnBarClose;
                IsOverlay = true;
                IsSuspendedWhileInactive = false;
                ChartTimeZoneId = "";
            }
            else if (State == State.DataLoaded)
            {
                completedDay = DateTime.MinValue;
                completedSummary = null;
                chartZone = NinjaTrader.Core.Globals.GeneralOptions.TimeZoneInfo;
                newYork = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");
                if (!String.IsNullOrWhiteSpace(ChartTimeZoneId))
                {
                    chartZone = null;
                    foreach (TimeZoneInfo zone in TimeZoneInfo.GetSystemTimeZones())
                        if (zone.Id == ChartTimeZoneId.Trim())
                            chartZone = zone;
                }
            }
        }

        private void ShowStatus(string text)
        {
            Draw.TextFixed(this, "FedeOpeningWatchStatus",
                "Fede M1 · Observación experimental\n" + text, TextPosition.TopLeft);
        }

        private static string Label(DateTime? value)
        {
            return value.HasValue ? value.Value.ToString("HH:mm") : "—";
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0 || (State != State.Historical && State != State.Realtime))
                return;
            if (chartZone == null)
            {
                ShowStatus("Configure ChartTimeZoneId según la zona horaria de NinjaTrader.");
                return;
            }
            bool minuteBars = BarsPeriod.BarsPeriodType == BarsPeriodType.Minute && BarsPeriod.Value == 1;
            bool halfMinutes = BarsPeriod.BarsPeriodType == BarsPeriodType.Second && BarsPeriod.Value == 30;
            if (Instrument.MasterInstrument.Name != "MNQ" || !(minuteBars || halfMinutes)
                || Calculate != Calculate.OnBarClose)
            {
                ShowStatus("Use MNQ de 1 minuto o 30 segundos con cálculo al cierre.");
                return;
            }

            DateTime chartClose = DateTime.SpecifyKind(Time[0], DateTimeKind.Unspecified);
            if (chartZone.IsInvalidTime(chartClose) || chartZone.IsAmbiguousTime(chartClose))
            {
                ShowStatus("Hora de gráfico ambigua o inválida.");
                return;
            }
            DateTime nowNy = TimeZoneInfo.ConvertTime(chartClose, chartZone, newYork);
            DateTime opening = nowNy.Date.AddHours(9).AddMinutes(30);
            string header = "Vela NY " + nowNy.ToString("yyyy-MM-dd HH:mm:ss") + "\n";
            if (nowNy < opening.AddMinutes(1) || nowNy > opening.AddMinutes(30))
            {
                if (completedDay == nowNy.Date && nowNy > opening.AddMinutes(30))
                    ShowStatus(header + "Resumen al corte de las 10:00 NY\n" + completedSummary);
                else
                    ShowStatus(header + "Ventana de observación de 09:31 a 10:00 NY");
                return;
            }
            completedDay = DateTime.MinValue;
            if (chartClose.Ticks % TimeSpan.TicksPerMinute != 0)
            {
                if (minuteBars || chartClose.Ticks % (30 * TimeSpan.TicksPerSecond) != 0)
                    ShowStatus(header + "Vela desalineada.");
                return;
            }

            // Rebuild from the same 09:28 prefix on each completed minute.
            int elapsed = (int)(nowNy - opening).TotalMinutes;
            int barsPerMinute = minuteBars ? 1 : 2;
            int required = barsPerMinute * (elapsed + 2);
            if (CurrentBar + 1 < required)
            {
                ShowStatus(header + "Faltan velas desde las 09:28 NY.");
                return;
            }
            for (int offset = 0; offset < required; offset++)
            {
                if (Time[offset] != chartClose.AddSeconds(-60 * offset / barsPerMinute))
                {
                    ShowStatus(header + "Serie incompleta o duplicada.");
                    return;
                }
            }

            DateTime? formed = null, wick = null, confirmed = null;
            bool bullish = false;
            double boundary = 0;
            for (int minute = 1; minute <= elapsed; minute++)
            {
                int offset = barsPerMinute * (elapsed - minute);
                DateTime cut = opening.AddMinutes(minute);
                double high = minuteBars ? High[offset] : Math.Max(High[offset], High[offset + 1]);
                double low = minuteBars ? Low[offset] : Math.Min(Low[offset], Low[offset + 1]);
                if (!formed.HasValue)
                {
                    if (minute > 15) break;
                    int first = offset + 2 * barsPerMinute;
                    double firstHigh = minuteBars ? High[first] : Math.Max(High[first], High[first + 1]);
                    double firstLow = minuteBars ? Low[first] : Math.Min(Low[first], Low[first + 1]);
                    if (low > firstHigh || high < firstLow)
                    {
                        formed = cut;
                        bullish = low > firstHigh;
                        boundary = bullish ? firstHigh : firstLow;
                    }
                    continue;
                }
                if (!wick.HasValue && (bullish ? low < boundary : high > boundary))
                    wick = cut;
                if (bullish ? Close[offset] < boundary : Close[offset] > boundary)
                {
                    confirmed = cut;
                    break;
                }
            }
            string summary = "Zona " + Label(formed) + "    Mecha " + Label(wick)
                + "    Cierre " + Label(confirmed);
            if (confirmed.HasValue && wick.HasValue)
                summary += "\nDiferencia de " + (confirmed.Value - wick.Value).TotalMinutes + " min";
            else if (!formed.HasValue && elapsed >= 15)
                summary += "\nSin zona en el intervalo de selección";
            else if (elapsed == 30)
                summary += wick.HasValue ? "\nSin cierre al corte" : "\nSin cruce al corte";
            if (elapsed == 30)
            {
                completedDay = nowNy.Date;
                completedSummary = summary;
            }
            ShowStatus(header + summary);
        }
    }
}
