FROM livekit/livekit-server:v1.8

COPY server/livekit.yaml /etc/livekit.yaml

EXPOSE 7880 7881

ENTRYPOINT ["/livekit-server"]
CMD ["--config", "/etc/livekit.yaml"]
