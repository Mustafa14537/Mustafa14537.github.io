"""Kanalın son videolarını YouTube RSS'ten alır, Short olup olmadığını bulur, videos.json yazar."""
import json, re, urllib.request, xml.etree.ElementTree as ET
CH = "UC-KBJBP4Ln8cnqVytUmN61A"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
UA = {"User-Agent": "Mozilla/5.0"}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None

def is_short(vid):
    op = urllib.request.build_opener(NoRedirect)
    try:
        r = op.open(urllib.request.Request(f"https://www.youtube.com/shorts/{vid}", method="HEAD", headers=UA), timeout=15)
        return r.status == 200
    except Exception:
        return False  # 303 → normal video

x = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/feeds/videos.xml?channel_id={CH}", headers=UA), timeout=30).read()
root = ET.fromstring(x)
out = []
for e in root.findall("a:entry", NS):
    vid = e.find("yt:videoId", NS).text
    sh = is_short(vid)
    out.append({"id": vid, "baslik": e.find("a:title", NS).text, "tarih": e.find("a:published", NS).text,
                "short": sh, "link": f"https://www.youtube.com/{'shorts/' + vid if sh else 'watch?v=' + vid}",
                "kapak": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"})
json.dump({"guncelleme": root.find("a:updated", NS).text if root.find("a:updated", NS) is not None else "", "videolar": out},
          open("videos.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "video;", sum(v["short"] for v in out), "short")
