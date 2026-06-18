FROM livekit/livekit-server:v1.8

COPY server/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 7880 7881

ENTRYPOINT ["/entrypoint.sh"]
