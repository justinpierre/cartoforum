FROM ubuntu:24.04 AS step1

ARG DEBIAN_FRONTEND=noninteractive
ARG GEOSERVER_VERSION=2.28.1
ENV GEOSERVER_HOME=/opt/geoserver

EXPOSE 8080

RUN mkdir -p ${GEOSERVER_HOME}
WORKDIR ${GEOSERVER_HOME}

RUN groupadd geos && \
    useradd -ms /bin/bash -g geos geos && \
    apt-get update && \
    apt-get install -y --no-install-recommends openjdk-21-jre-headless unzip wget && \
    wget -q "https://sourceforge.net/projects/geoserver/files/GeoServer/${GEOSERVER_VERSION}/geoserver-${GEOSERVER_VERSION}-bin.zip/download" \
        -O ${GEOSERVER_HOME}/geoserver.zip && \
    unzip ${GEOSERVER_HOME}/geoserver.zip -d ${GEOSERVER_HOME} && \
    rm ${GEOSERVER_HOME}/geoserver.zip && \
    chown -R geos:geos ${GEOSERVER_HOME} && \
    rm -rf /var/lib/apt/lists/*

USER geos
ENV HOME=/home/geos

ENTRYPOINT ["/opt/geoserver/bin/startup.sh"]