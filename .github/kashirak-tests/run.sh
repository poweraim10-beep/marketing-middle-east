#!/bin/bash
# بوابة فحص «كاشيرك»: كل الفحوصات لازم تنجح، وإلا التحديث ما بينزل للزبائن
cd "$(dirname "$0")"; mkdir -p out; FAIL=""
judge(){ local t=$1 f=out/$1.txt
  if grep -qE '^❌|FAIL|Traceback|Error:' $f; then return 1; fi
  if [ $t = smoke ] && ! grep -q 'light total errors 0' $f; then return 1; fi
  if [ $t = smoke ] && ! grep -q 'dark total errors 0' $f; then return 1; fi
  if [ $t = junk ] && ! grep -q 'JUNK: none' $f; then return 1; fi
  if [ $t = reg ] && [ "$(grep -c '✅' $f)" -lt 21 ]; then return 1; fi
  if [ $t = rc ] && ! grep -q 'IDENTICAL' $f; then return 1; fi
  if grep -qE '^errors \[.+\]' $f; then return 1; fi
  return 0; }
runone(){ local t=$1; for try in 1 2; do timeout 400 python3 $t.py > out/$t.txt 2>&1; if judge $t; then echo "✅ $t"; return 0; fi; done; echo "❌ $t"; return 1; }
export -f judge runone
cat LIST | tr ' ' '\n' | grep . | xargs -P ${PAR:-4} -I{} bash -c 'runone {}' | tee out/summary.txt
if grep -q '^❌' out/summary.txt; then echo "=== فشل:"; grep '^❌' out/summary.txt; for t in $(grep '^❌' out/summary.txt | cut -c5-); do echo "----- $t"; grep -E '❌|FAIL|Error|Traceback|errors' out/$t.txt | head -15; done; exit 1; fi
echo "=== كل الفحوصات نجحت ($(grep -c '^✅' out/summary.txt))"
