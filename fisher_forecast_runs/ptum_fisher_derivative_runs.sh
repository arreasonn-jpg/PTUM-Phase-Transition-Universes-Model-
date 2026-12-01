cd ~/projects/PTUM
rm -rf /tmp/fr
mkdir -p /tmp/fr
PY=.venv/bin/python
date -u +"basla %H:%MZ"
$PY /tmp/fr1.py s4 > /tmp/fr/s4.out 2>&1 &
$PY /tmp/fr1.py hdl > /tmp/fr/hdl.out 2>&1 &
wait
date -u +"s4 ve hdl bitti %H:%MZ"
$PY /tmp/fr1.py hd12 > /tmp/fr/hd12.out 2>&1
date -u +"bitis %H:%MZ"
for n in s4 hdl hd12; do
  echo "### $n"
  grep -c "file True" /tmp/fr/$n.out
  grep -v "file True" /tmp/fr/$n.out | head -n 6 | cut -c1-100
done
