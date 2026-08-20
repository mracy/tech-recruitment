#!/bin/bash
# Odoo Entrypoint Script
# Generates configuration from template using environment variables

set -e

# Function to substitute environment variables in template
substitute_env() {
    local template_file="$1"
    local output_file="$2"
    
    # Use envsubst to replace ${VAR} patterns
    if command -v envsubst >/dev/null 2>&1; then
        envsubst < "$template_file" > "$output_file"
    else
        # Fallback: manual substitution using sed
        cp "$template_file" "$output_file"
        while IFS='=' read -r key value; do
            # Skip comments and empty lines
            [[ "$key" =~ ^#.*$ ]] && continue
            [[ -z "$key" ]] && continue
            # Escape special characters in value for sed
            escaped_value=$(printf '%s\n' "$value" | sed 's/[[\.*^$()+?{|/]/\\&/g')
            sed -i "s|\$${key}|${escaped_value}|g" "$output_file"
        done < <(env)
    fi
}

# Generate odoo.conf from template
echo "Generating odoo.conf from template..."
substitute_env "/etc/odoo/odoo.conf.template" "/etc/odoo/odoo.conf"

# Verify the generated config
echo "Generated odoo.conf:"
cat /etc/odoo/odoo.conf

# Wait for database to be ready
echo "Waiting for database to be ready..."
until pg_isready -h "${POSTGRES_HOST}" -p "${POSTGRES_PORT}" -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" >/dev/null 2>&1; do
    echo "Database not ready, waiting..."
    sleep 2
done
echo "Database is ready!"

# Run database initialization if needed
if [ "${1}" = "odoo" ]; then
    # Check if database needs initialization
    if ! psql -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" -c "SELECT 1 FROM ir_module_module WHERE name='base' AND state='installed';" >/dev/null 2>&1; then
        echo "Initializing database..."
        odoo -c /etc/odoo/odoo.conf -d "${POSTGRES_DB}" -i base --stop-after-init
    fi
fi

# Execute the main command
exec "$@"