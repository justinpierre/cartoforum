FROM ubuntu:24.04 AS step1

ARG DEBIAN_FRONTEND=noninteractive
ENV TZ=Canada/Eastern
ENV LANG=en_US.UTF-8
ENV LANGUAGE=en_US:en
ENV LC_ALL=en_US.UTF-8

# Have to specify timezone.
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone
EXPOSE 5432
COPY ./build_db.sh /home
RUN printf '#!/bin/sh\nexit 0\n' > /usr/sbin/policy-rc.d && \
	apt-get update && \
	apt-get install -y --no-install-recommends \
		locales \
		postgis \
		postgresql-16 \
		postgresql-16-postgis-3 \
		postgresql-client-16 \
		unzip && \
	locale-gen en_US.UTF-8 && \
	echo "local all all trust" > /etc/postgresql/16/main/pg_hba.conf && \
	echo "host all all 0.0.0.0/0 md5" >> /etc/postgresql/16/main/pg_hba.conf && \
	echo "listen_addresses = '*'" >> /etc/postgresql/16/main/postgresql.conf && \
	sed -i -e 's/\r$//' /home/build_db.sh && \
	chmod 755 /home/build_db.sh && \
	rm -rf /var/lib/apt/lists/*

USER postgres

CMD ["/usr/lib/postgresql/16/bin/postgres", "-D", "/var/lib/postgresql/16/main", "-c", "config_file=/etc/postgresql/16/main/postgresql.conf"]