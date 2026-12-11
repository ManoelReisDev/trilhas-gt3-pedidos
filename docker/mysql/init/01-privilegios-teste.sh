#!/bin/sh
set -eu

# GRANT trata % e _ como curingas mesmo entre crases.
banco_teste=$(printf '%s' "test_${MYSQL_DATABASE:?}" | sed 's/\\/\\\\/g; s/`/``/g; s/[%_]/\\&/g')
usuario=$(printf '%s' "${MYSQL_USER:?}" | sed "s/\\\\/\\\\\\\\/g; s/'/''/g")

mysql --protocol=socket --user=root --password="${MYSQL_ROOT_PASSWORD:?}" --binary-mode <<SQL
GRANT ALL PRIVILEGES ON \`${banco_teste}\`.* TO '${usuario}'@'%';
SQL
