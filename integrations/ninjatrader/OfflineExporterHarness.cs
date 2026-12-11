// TEST ONLY. Never import into NinjaTrader. Minimal simulated API, not vendor assemblies.
using System;
using System.IO;
using System.Globalization;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;
namespace NinjaTrader.Data {
    public enum BarsPeriodType { Second, Minute }
    public class Period { public BarsPeriodType BarsPeriodType = BarsPeriodType.Second; public int Value=30; }
}
namespace NinjaTrader.NinjaScript {
    public class NinjaScriptPropertyAttribute : Attribute {}
    public enum State { SetDefaults, DataLoaded, Historical, Realtime }
    public enum Calculate { OnBarClose, OnEachTick, OnPriceChange }
    public class Master { public string MergePolicy="DoNotMerge"; }
    public class InstrumentStub { public string FullName="MNQ 12-26"; public Master MasterInstrument=new Master(); }
    public class Indicator {
        public State State; public Calculate Calculate; public string Name;
        public bool IsOverlay, IsSuspendedWhileInactive;
        public Period BarsPeriod=new Period(); public double TickSize=.25;
        public InstrumentStub Instrument=new InstrumentStub(); public int BarsInProgress;
        public DateTime[] Time=new DateTime[1];
        public double[] Open={100}, High={101}, Low={99}, Close={100.25}, Volume={7};
        protected virtual void OnStateChange() {}
        protected virtual void OnBarUpdate() {}
        public void Transition(State s){State=s; OnStateChange();}
        public void Update(){OnBarUpdate();}
        protected void Print(string s){Console.WriteLine(s);}
    }
}
public class OfflineExporterHarness {
    static void Require(bool b,string label){if(!b)throw new Exception(label);}
    static DateTime start=new DateTime(2026,9,16,11,30,30,DateTimeKind.Utc);
    static string Stamp(DateTime t){return t.ToString("yyyyMMdd'T'HHmmss'Z'",CultureInfo.InvariantCulture);}
    static FedeClosedBarExport Init(string folder,bool enabled,DateTime first,bool badPeriod=false,bool badCalculate=false){
        Directory.CreateDirectory(folder);
        var e=new FedeClosedBarExport();e.Transition(State.SetDefaults);
        Require(!e.AuthorizedLocalExport,"not disabled by default");
        e.OutputFolder=folder;e.ChartTimeIsUtc=true;e.AuthorizedLocalExport=enabled;
        e.FirstCloseUtc=Stamp(first);e.LastCloseUtc=Stamp(first.AddSeconds(419*30));
        if(badPeriod)e.BarsPeriod.Value=60;
        if(badCalculate)e.Calculate=Calculate.OnEachTick;
        e.Transition(State.DataLoaded);e.Transition(State.Historical);e.Time[0]=first;
        return e;
    }
    static string Stem(string folder,DateTime t){return Path.Combine(folder,"MNQZ2026_"+Stamp(t));}
    static void Faulted(string folder){Require(File.Exists(Path.Combine(folder,"FAULT")),"missing fault marker");}
    static void Empty(string folder){Require(Directory.GetFiles(folder,"*.bar").Length==0,"unexpected export");}
    static void Main(string[] args){
        string root=args[0], f=Path.Combine(root,"disabled");
        var e=Init(f,false,start);e.Update();Empty(f);
        f=Path.Combine(root,"valid");e=Init(f,true,start);
        for(int i=0;i<420;i++){
            e.Time[0]=start.AddSeconds(30*i);
            if(i==240)e.Transition(State.Realtime);
            e.Update();e.Update();
        }
        Require(Directory.GetFiles(f,"*.historical.bar").Length==240,"historical count");
        Require(Directory.GetFiles(f,"*.realtime.bar").Length==180,"realtime count");
        Require(Directory.GetFiles(f,"*.tmp").Length==0,"temporary files");
        Require(File.ReadAllText(Stem(f,start)+".historical.bar")=="MNQZ2026,"+Stamp(start)+",400,404,396,401,7","wire format");
        e.Time[0]=start;e.Update();
        Require(File.Exists(Stem(f,start)+".realtime.bar"),"matching cross-mode export");
        e.Close[0]=100.5;e.Update();Faulted(f);
        Require(File.ReadAllText(Stem(f,start)+".realtime.bar").EndsWith(",401,7"),"overwritten");
        f=Path.Combine(root,"bad_ohlc");e=Init(f,true,start);e.High[0]=99;e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"bad_volume");e=Init(f,true,start);e.Volume[0]=double.NaN;e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"bad_price");e=Init(f,true,start);e.Open[0]=100.1;e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"bad_grid");e=Init(f,true,start);e.Time[0]=start.AddSeconds(1);e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"bad_period");e=Init(f,true,start,true);e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"bad_calculate");e=Init(f,true,start,false,true);e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"changed_calculate");e=Init(f,true,start);e.Calculate=Calculate.OnPriceChange;e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"prior_fault");Directory.CreateDirectory(f);File.WriteAllText(Path.Combine(f,"FAULT"),"prior");
        e=Init(f,true,start);e.Update();Faulted(f);Empty(f);
        f=Path.Combine(root,"future");DateTime future=DateTime.UtcNow.Date.AddDays(1);e=Init(f,true,future);e.Update();Faulted(f);Empty(f);
        Console.WriteLine("OFFLINE_HARNESS_OK");
    }
}
