# The voice engine, built from source for the computer it runs on, and the small server in front of it.
FROM debian:bookworm-slim AS build
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates cmake g++ git make xz-utils && rm -rf /var/lib/apt/lists/*
# VoxCPM.cpp (Apache-2.0), at one commit.
ARG ENGINE_COMMIT=e5b89534e379c79b923c9969b79c3858d140bedb
RUN git init -q /src && cd /src && git remote add origin https://github.com/bluryar/VoxCPM.cpp.git \
 && git fetch -q --depth 1 origin $ENGINE_COMMIT && git checkout -q FETCH_HEAD
ARG JOBS=4
RUN cmake -S /src -B /build -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DVOXCPM_BUILD_TESTS=OFF \
      -DVOXCPM_BUILD_BENCHMARK=OFF -DVOXCPM_ENABLE_MP3=OFF -DVOXCPM_ENABLE_OPUS=OFF \
 && cmake --build /build --target voxcpm_tts -j $JOBS \
 && cp "$(find /build -name voxcpm_tts -type f | head -1)" /voxcpm_tts && cp /src/LICENSE /LICENSE.voxcpm

FROM python:3.13-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* \
 && useradd -m voices && mkdir /data && chown voices /data
COPY --from=build /voxcpm_tts /usr/local/bin/voxcpm_tts
COPY --from=build /LICENSE.voxcpm /usr/share/doc/voxcpm/LICENSE
COPY server.py /app/server.py
USER voices
VOLUME /data
EXPOSE 8795
ENTRYPOINT ["python3", "/app/server.py"]
