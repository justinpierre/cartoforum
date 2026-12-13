FROM ubuntu:20.04 AS step1

ARG PYTHON="3.9"
ENV TZ=Canada/Eastern
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone
ARG DEBIAN_FRONTEND=noninteractive 
ENV PATH /usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
ENV cf_home /cartoforum
ENV cf /cartoforum/cartoforum_api

RUN mkdir -p ${cf_home} && \
    mkdir /${cf_home}/tests

FROM step1 as step2

RUN apt-get -y update && \
    apt-get install -y python-dev && \
    apt-get install -y pkg-config && \
    apt-get install -y locales && locale-gen en_US.UTF-8 && \
    apt-get install -y wget && \ 
    apt-get clean

FROM step2 as step3

RUN apt-get -y update && \
    apt-get -y install curl && \
    apt-get -y install wget && \
    apt-get -y install zip && \
    apt-get -y install unzip && \
    apt-get -y install build-essential && \
    apt-get -y install locales && locale-gen en_US.UTF-8 && \
    apt-get -y install net-tools && \
    apt-get -y install software-properties-common && \    
    apt-get -y install python3-pip && \     
    apt-get clean

RUN echo 'export PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin' >> ~/.bashrc && \
    apt-get update && \
    apt-get -y install python${PYTHON} && \
    apt-get -y install python${PYTHON}-dev && \
    apt-get -y install python${PYTHON}-venv && \
    apt-get -y install libpq-dev && \
    apt-get -y install nginx && \
    python3.9 -m pip install psycopg2 && \
    python3.9 -m pip install sqlalchemy && \
    python3.9 -m pip install flask && \
    python3.9 -m pip install flask-mail

COPY ./localhost.conf /etc/nginx/conf.d

RUN rm /etc/nginx/sites-enabled/default && nginx -t

ENTRYPOINT ["tail", "-f", "/dev/null"]