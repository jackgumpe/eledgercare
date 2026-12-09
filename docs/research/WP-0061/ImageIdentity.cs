using System;
using System.IO;
using Microsoft.Diagnostics.Tracing;
using Microsoft.Diagnostics.Tracing.Parsers;
using Microsoft.Diagnostics.Tracing.Parsers.Kernel;

// Count image metadata in a retained ETL. Return only totals and facts about the target image.
public static class ImageIdentity
{
    public static int[] Count(string path, int workerPid, ulong imageBase, Guid expectedGuid, int age, long size, uint stamp, uint checksum)
    {
        int[] counts = new int[12];
        using (var source = new ETWTraceEventSource(path))
        {
            var symbols = new SymbolTraceEventParser(source);
            symbols.ImageID += e => {
                counts[0]++;
                if (e.ImageBase == imageBase && e.ProcessID == workerPid) counts[1]++;
                if (Path.GetFileName(e.OriginalFileName).Equals("ntdll.dll", StringComparison.OrdinalIgnoreCase)) counts[2]++;
            };
            symbols.ImageIDDbgID_RSDS += e => {
                counts[3]++;
                if (e.ProcessID == workerPid && e.ImageBase == imageBase) counts[4]++;
                if (e.GuidSig == expectedGuid && e.Age == age) {
                    counts[5]++;
                    if (e.ProcessID == workerPid && e.ImageBase == imageBase) counts[6]++;
                }
            };
            Action<ImageLoadTraceData> check = e => {
                if (e.ProcessID != workerPid || e.ImageBase != imageBase) return;
                counts[7]++;
                if (e.ImageSize == size && unchecked((uint)e.TimeDateStamp) == stamp && unchecked((uint)e.ImageChecksum) == checksum) counts[11]++;
                if (e.TimeDateStamp != 0) counts[8]++;
            };
            var kernel = source.Kernel;
            kernel.ImageLoad += check;
            kernel.ImageDCStart += check;
            kernel.ImageDCStop += check;
            kernel.ImageUnload += check;
            source.AllEvents += e => { counts[9]++; if (e.ProviderGuid == SymbolTraceEventParser.ProviderGuid) counts[10]++; };
            source.Process();
        }
        return counts;
    }
}
