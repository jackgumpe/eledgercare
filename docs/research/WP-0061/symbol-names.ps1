param([string]$Dir)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")





[void][Reflection.Assembly]::LoadFrom((Join-Path $lib 'Dia2Lib.dll'))
$r=[Microsoft.Diagnostics.Symbols.SymbolReader]::new([IO.StringWriter]::new(),$Dir,$null)
$mod=$r.OpenSymbolFile((Get-ChildItem $Dir -Recurse -File -Filter ntdll.pdb|Select-Object -First 1).FullName)
$src=@"
using System;
using System.Collections.Generic;
using Dia2Lib;
public class SymbolExtent {
 public static string[] Query(object obj) {
  var s=(IDiaSession)obj;
  var g=s.globalScope;var lines=new List<string>();
  lines.Add("PDB|"+g.guid.ToString()+"|"+g.age);
  foreach(string name in new string[]{"crc32_sse42_simd_","crc32_z","RtlComputeCrc32"}) {
   foreach(var tag in new[]{SymTagEnum.SymTagFunction,SymTagEnum.SymTagPublicSymbol}) {
    IDiaEnumSymbols found;s.findChildren(g,tag,name,1,out found);
    for(uint i=0;i<found.count;i++){
      var v=found.Item(i); uint count=0;
      try {s.getNumberOfFunctionFragments_RVA(v.relativeVirtualAddress,(uint)v.length,out count);} catch(System.Runtime.InteropServices.COMException) {}
      uint fragStart=0,fragLength=0;
      if(count==1){s.getFunctionFragments_RVA(v.relativeVirtualAddress,(uint)v.length,1,out fragStart,out fragLength);}
      lines.Add(name+"|"+v.name+"|"+v.symTag+"|"+v.relativeVirtualAddress+"|"+v.length+"|"+v.isSplitted+"|"+count+"|"+fragStart+"|"+fragLength);
    }
   }
  }
  return lines.ToArray();
 }
}
"@
$refs=@((Join-Path $lib 'Dia2Lib.dll'))+@((Get-ChildItem (Join-Path $PSHOME 'ref/*.dll')).FullName)
Add-Type -TypeDefinition $src -ReferencedAssemblies $refs
$session=$mod.GetType().GetField('m_session',[Reflection.BindingFlags]'Instance,NonPublic').GetValue($mod)
[SymbolExtent]::Query($session)
$r.Dispose()
