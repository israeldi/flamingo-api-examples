#!/usr/bin/env bash
set -euo pipefail
source_dir="$GITHUB_WORKSPACE/integrations/woocommerce/shelfrelay-for-woocommerce"
test_dir="$GITHUB_WORKSPACE/integrations/woocommerce/verification/0.1.5"
test_root="$(mktemp -d "$RUNNER_TEMP/shelfrelay-qa.XXXXXXXX")"
site_url=http://shelfrelay.test
export WP_CLI_CACHE_DIR="$test_root/wp-cli-cache"
export WP_CLI_CONFIG_PATH=/dev/null
cleanup() {
  status=$?
  trap - EXIT
  debug_log="$test_root/wordpress/wp-content/debug.log"
  if [[ -f "$debug_log" ]]; then
    echo '--- WordPress debug log (disposable fixture, including failures) ---'
    cat "$debug_log"
    if grep -E 'PHP (Fatal error|Parse error)|WordPress database error|wpdb::prepare.*incorrectly' "$debug_log"; then
      echo 'Fatal, database or prepare diagnostic detected'
      status=1
    fi
  fi
  rm -rf -- "$test_root"
  exit "$status"
}
trap cleanup EXIT
sudo apt-get update -qq
sudo apt-get install -y -qq php-cli php-mysql php-xml php-curl php-mbstring php-zip default-mysql-client
php -v
php -m
find "$source_dir" -type f -name '*.php' -print0 | xargs -0 -n 1 php -l
php -l "$test_dir/wordpress-smoke.php"
curl --fail --show-error --silent --location --proto '=https' --tlsv1.2 --output "$test_root/wp-cli.phar" https://github.com/wp-cli/wp-cli/releases/download/v2.12.0/wp-cli-2.12.0.phar
mkdir "$test_root/wordpress"
wpqa() { php "$test_root/wp-cli.phar" --path="$test_root/wordpress" "$@"; }
wpqa --info
wpqa core download --version=7.2 --skip-content
wpqa core verify-checksums
wpqa config create --dbname=shelfrelay_qa --dbuser=shelfrelay_qa --dbpass=disposable-ci-only --dbhost=127.0.0.1:33306 --dbprefix=srqa_
wpqa config set WP_DEBUG true --raw
wpqa config set WP_DEBUG_LOG true --raw
wpqa config set WP_DEBUG_DISPLAY false --raw
wpqa config set DISABLE_WP_CRON true --raw
wpqa core install --url="$site_url" --title='ShelfRelay disposable QA' --admin_user=qa_admin --admin_password="$(openssl rand -hex 24)" --admin_email=qa@example.invalid --skip-email
# Store the fixture URL explicitly so installation URL guessing does not affect the smoke test.
wpqa option update siteurl "$site_url"
wpqa option update home "$site_url"
wpqa plugin install woocommerce --version=11.3.1
wpqa plugin install plugin-check --version=2.2.0
wpqa config set WP_HTTP_BLOCK_EXTERNAL true --raw
wpqa plugin activate woocommerce plugin-check
cp -a "$source_dir" "$test_root/wordpress/wp-content/plugins/shelfrelay-for-woocommerce"
wpqa plugin activate shelfrelay-for-woocommerce
wpqa plugin list --skip-update-check --fields=name,status,version
wpqa eval-file "$test_dir/wordpress-smoke.php"
set +e
wpqa plugin check shelfrelay-for-woocommerce --require="$test_root/wordpress/wp-content/plugins/plugin-check/cli.php"
pcp_status=$?
set -e
echo "PLUGIN_CHECK_EXIT_STATUS=$pcp_status"
exit "$pcp_status"
