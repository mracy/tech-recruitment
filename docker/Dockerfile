FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libpq-dev \
    libxml2-dev \
    libxslt1-dev \
    libldap2-dev \
    libsasl2-dev \
    libssl-dev \
    libjpeg-dev \
    zlib1g-dev \
    libfreetype6-dev \
    liblcms2-dev \
    libopenjp2-7-dev \
    libtiff-dev \
    libwebp-dev \
    libharfbuzz-dev \
    libfribidi-dev \
    libxcb1-dev \
    libpango1.0-dev \
    libcairo2-dev \
    libgdk-pixbuf-2.0-dev \
    libffi-dev \
    git \
    curl \
    wget \
    vim \
    gettext-base \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Clone Odoo 19.0 from source
WORKDIR /usr/src
RUN git clone --depth 1 --branch 19.0 https://github.com/odoo/odoo.git

# Install Odoo in development mode
WORKDIR /usr/src/odoo
RUN pip install --no-cache-dir -e .

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Copy entrypoint script and make executable
COPY docker/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

# Copy config template
COPY config/odoo.conf.template /etc/odoo/odoo.conf.template

# Create odoo user and set permissions
RUN useradd -m -d /home/odoo -s /bin/bash odoo \
    && mkdir -p /var/lib/odoo \
    && chown -R odoo:odoo /usr/src/odoo /var/lib/odoo /etc/odoo

USER odoo

EXPOSE 8069 8072

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["odoo", "-c", "/etc/odoo/odoo.conf"]