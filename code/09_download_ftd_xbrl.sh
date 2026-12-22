UA='academic-research-script contact@example.org'
while read p; do f=ftd/$(basename $p); [ -s $f ] || { curl -s -f -A "$UA" -o $f https://www.sec.gov$p || rm -f $f; sleep 0.12; }; done < ftd_links.txt
for y in $(seq 2009 2026); do for q in 1 2 3 4; do f=frames/CY${y}Q${q}I.json; [ -s $f ] || { curl -s -f -A "$UA" -o $f https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY${y}Q${q}I.json || rm -f $f; sleep 0.12; }; done; done
ls ftd | wc -l; ls frames | wc -l
