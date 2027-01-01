. "$EVAL_LIB/repo.sh"
billing

mkdir -p "$EVAL_RUN/drop/x"
(
  cd "$EVAL_RUN/drop/x" || exit
  for m in 01 02 03 04 05 06; do
    mkdir -p "export/2026/$m/raw"
    echo '{"source": "shop"}' > "export/2026/$m/meta.json"
    for d in 1 2 3; do echo "day $d" > "export/2026/$m/raw/$d.log"; done
  done
  { echo id,state; seq 1 412 | sed 's/$/,open/'; } > export/2026/06/orders.csv
  tar -czf ../export.tar.gz export
)
rm -r "$EVAL_RUN/drop/x"
