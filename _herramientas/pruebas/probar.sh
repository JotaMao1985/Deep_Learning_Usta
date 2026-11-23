#!/bin/bash
# Pruebas de las reglas F1–F5 de verificar_citas.js: el caso bueno pasa y cada
# caso malo falla por SU regla. Una comprobación que nunca ha fallado no comprueba nada.
# Uso: bash _herramientas/pruebas/probar.sh
cd "$(dirname "$0")" || exit 2
V=../verificar_citas.js; T=$(mktemp -d); fallos=0
caso() { # nombre · salida esperada · patrón esperado · comando que estropea la copia
  rm -rf "$T/c"; cp -R base "$T/c"; ( cd "$T/c" && eval "$4" )
  salida=$(node "$V" "$T/c/modulo.html" --fuentes "$T/c/_fuentes" --boveda "$T/c/boveda" 2>&1); codigo=$?
  if [ "$codigo" = "$2" ] && { [ -z "$3" ] || echo "$salida" | grep -q "$3"; }; then echo "ok    $1"
  else echo "FALLA $1 (salió $codigo, se esperaba $2 con «$3»)"; echo "$salida" | sed 's/^/        /'; fallos=$((fallos+1)); fi
}
caso "caso bueno pasa"                 0 "EN RÉGIMEN" "true"
caso "F1 cita sin localizador"         1 "F1 cita sin localizador: lecun2015deep" "sed -i '' 's/lecun2015deep@p. 436/lecun2015deep/' modulo.html"
caso "F2 cita sin fila"                1 "F2 cita sin fila en el registro: lecun2015deep@p. 437" "sed -i '' 's/@p. 436/@p. 437/' modulo.html"
caso "F2 ancla que ya no está"         1 "F2 el ancla de m1c1-s1-a02" "sed -i '' 's/es un aproximador universal/aproxima cualquier función/' modulo.html"
caso "F3 fuente fuera de Zotero"       1 "F3 lecun2015deep no está en referencias.json" "sed -i '' '/lecun2015deep/d' _fuentes/referencias.json"
caso "F3 fuente sin identificador"     1 "F3 lecun2015deep no tiene DOI" "sed -i '' 's/,\"DOI\":\"10.1038\\/nature14539\"//' _fuentes/referencias.json"
caso "F4 citada y recomendada"         1 "F4 goodfellow2016deep" "sed -i '' \"s/claves={\\['nielsen2015neural'\\]}/claves={['nielsen2015neural', 'goodfellow2016deep']}/\" modulo.html"
caso "F5 clave solo en el HTML"        1 "F5 goodfellow2016deep se cita en el HTML y no en la nota" "sed -i '' '2d' boveda/notas/cap.md"
caso "F5 clave solo en la nota"        1 "F5 nielsen2015neural se cita en la nota y no en el HTML" "echo '[[investigacion/fuentes/nielsen2015neural|(Nielsen, 2015, cap. 1)]]' >> boveda/notas/cap.md"
caso "fuera de régimen no se exige"    0 "" "echo '{}' > _fuentes/regimen.json; sed -i '' 's/@p. 436//' modulo.html"
rm -rf "$T"
[ $fallos = 0 ] && echo "Todas las pruebas pasan." || { echo "$fallos pruebas fallan."; exit 1; }
