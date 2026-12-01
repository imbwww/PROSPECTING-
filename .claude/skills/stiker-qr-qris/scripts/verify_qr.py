"""Check that the generated PDF carries exactly the same QR payload at the same machine position
as the source PDF. Usage: python3 verify_qr.py source.pdf generated.pdf  (exit 1 on any mismatch)"""
import sys
from decode_qr import decode
a, b = decode(sys.argv[1]), decode(sys.argv[2])
bad = 0
for o in a:
    m = [n for n in b if n["page"] == o["page"]
         and abs(n["x"] + n["w"]/2 - o["x"] - o["w"]/2) < 40
         and abs(n["y"] + n["h"]/2 - o["y"] - o["h"]/2) < 40]
    if len(m) != 1 or m[0]["text"] != o["text"]:
        bad += 1; print("MISMATCH page", o["page"], round(o["x"]), round(o["y"]))
print(f"matched {len(a)-bad} of {len(a)} (generated has {len(b)})")
sys.exit(1 if bad or len(a) != len(b) else 0)
