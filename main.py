#!/usr/bin/env python3
"""Read-only structural validator for ESRI .shp files."""
import argparse, json, struct, sys
from pathlib import Path
TYPES={0:"Null",1:"Point",3:"PolyLine",5:"Polygon",8:"MultiPoint",11:"PointZ",13:"PolyLineZ",15:"PolygonZ",18:"MultiPointZ",21:"PointM",23:"PolyLineM",25:"PolygonM",28:"MultiPointM",31:"MultiPatch"}
def inspect(path):
    data=Path(path).read_bytes()
    if len(data)<100: raise ValueError("file is shorter than the 100-byte shapefile header")
    code=struct.unpack(">i",data[0:4])[0]
    if code!=9994: raise ValueError(f"invalid file code {code}; expected 9994")
    words=struct.unpack(">i",data[24:28])[0]; version=struct.unpack("<i",data[28:32])[0]; shape=struct.unpack("<i",data[32:36])[0]
    if version!=1000: raise ValueError(f"unsupported shapefile version {version}")
    if words*2!=len(data): raise ValueError(f"header declares {words*2} bytes but file has {len(data)}")
    bounds=struct.unpack("<4d",data[36:68]); pos=100; records=[]; issues=[]
    while pos<len(data):
        if pos+8>len(data): raise ValueError(f"truncated record header at byte {pos}")
        number,length_words=struct.unpack(">2i",data[pos:pos+8]); pos+=8; size=length_words*2
        if size<4 or pos+size>len(data): raise ValueError(f"invalid record {number} length")
        record_shape=struct.unpack("<i",data[pos:pos+4])[0]
        if record_shape not in TYPES: issues.append(f"record {number}: unknown shape type {record_shape}")
        if record_shape not in (0,shape): issues.append(f"record {number}: shape type {record_shape} differs from file header {shape}")
        records.append({"number":number,"bytes":size,"shape_type":record_shape,"shape_name":TYPES.get(record_shape,"Unknown")}); pos+=size
    return {"file_bytes":len(data),"version":version,"shape_type":shape,"shape_name":TYPES.get(shape,"Unknown"),"record_count":len(records),"bounds":{"min_x":bounds[0],"min_y":bounds[1],"max_x":bounds[2],"max_y":bounds[3]},"records":records,"issues":issues,"ok":not issues}
def self_test():
    h=bytearray(100); struct.pack_into(">i",h,0,9994); struct.pack_into(">i",h,24,54); struct.pack_into("<i",h,28,1000); struct.pack_into("<i",h,32,0)
    record=struct.pack(">2i",1,2)+struct.pack("<i",0)
    import tempfile
    with tempfile.NamedTemporaryFile() as f:
        f.write(h+record); f.flush(); r=inspect(f.name)
    assert r["record_count"]==1 and r["shape_name"]=="Null" and r["ok"]
    print("self-test: PASS")
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",nargs="?"); ap.add_argument("--json",action="store_true"); ap.add_argument("--self-test",action="store_true"); a=ap.parse_args()
    if a.self_test: self_test(); return
    if not a.file: ap.error("provide a .shp file or use --self-test")
    try: r=inspect(a.file)
    except (OSError,ValueError,struct.error) as e: print(f"shapefile-check: error: {e}",file=sys.stderr); raise SystemExit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"{r['shape_name']} · {r['record_count']} records · {r['file_bytes']} bytes"); print("bounds:",r["bounds"])
        for issue in r["issues"]: print("WARN:",issue)
if __name__=="__main__": main()
