#pragma warning disable 0618 // Native QPC ticks are required for the frozen marker joins.
using System;
using System.IO;
using Microsoft.Diagnostics.Tracing;
using Microsoft.Diagnostics.Tracing.Parsers.Kernel;

public static class BaseSamples
{
    public static void Extract(string input, string output, int pid, int tid)
    {
        using (var stream = new ETWTraceEventSource(input))
        using (var writer = new StreamWriter(output, false, new System.Text.UTF8Encoding(false)))
        {
            long ordinal = -1;
            var parser = stream.Kernel;
            parser.PerfInfoSample += delegate(SampledProfileTraceData data) {};
            parser.EventTraceHeader += delegate(EventTraceHeaderTraceData header) {
                writer.WriteLine("H\t{0}\t{1}\t{2}\t{3}", header.PerfFreq, header.ReservedFlags, header.EventsLost, header.BuffersLost);
            };
            parser.ProcessStart += delegate(ProcessTraceData e) { if(e.ProcessID == pid) writer.WriteLine("L\tprocess\t1\t{0}",e.TimeStampQPC); };
            parser.ProcessStop += delegate(ProcessTraceData e) { if(e.ProcessID == pid) writer.WriteLine("L\tprocess\t2\t{0}",e.TimeStampQPC); };
            parser.ThreadStart += delegate(ThreadTraceData e) { if(e.ProcessID == pid && e.ThreadID==tid) writer.WriteLine("L\tthread\t1\t{0}",e.TimeStampQPC); };
            parser.ThreadStop += delegate(ThreadTraceData e) { if(e.ProcessID == pid && e.ThreadID==tid) writer.WriteLine("L\tthread\t2\t{0}",e.TimeStampQPC); };
            stream.AllEvents += delegate(TraceEvent e) {
                ordinal++;
                if(e.ProviderGuid == new Guid("7948046e-65ce-4a62-874e-af891e412c3b") && e.ProcessID==pid && e.ThreadID==tid) {
                    string value = System.Text.Encoding.Unicode.GetString(e.EventData()).TrimEnd((char)0);
                    if(value.StartsWith("ELD060-")) writer.WriteLine("M\t{0}\t{1}",value,e.TimeStampQPC);
                }
                var sample = e as SampledProfileTraceData;
                if (sample == null || sample.ThreadID != tid) return;
                int width = sample.PointerSize;
                byte[] bytes = sample.EventData();
                bool full = (width == 8 || width == 4) && bytes.Length >= width + 4;
                string payload = full ? (width == 8 ? BitConverter.ToUInt64(bytes,0) : BitConverter.ToUInt32(bytes,0)).ToString("x") : "";
                string target = full ? BitConverter.ToUInt32(bytes,width).ToString() : "";
                string typed = full ? sample.InstructionPointer.ToString("x") : "";
                writer.WriteLine("S\t{0}\t{1}\t{2}\t{3}\t{4}\t{5}\t{6}\t{7}\t{8}\t{9}\t{10}\t{11}\t{12}",ordinal,sample.TimeStampQPC,
                    sample.ProcessorNumber,(int)sample.Version,width,bytes.Length,typed,payload,target,sample.ThreadID,sample.ProcessID,sample.TaskGuid,(int)sample.Opcode);
            };
            stream.Process();
            writer.WriteLine("N\t{0}",ordinal+1);
        }
    }
}
