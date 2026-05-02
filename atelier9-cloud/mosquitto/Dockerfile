FROM eclipse-mosquitto:latest

RUN echo "listener 1883" > /mosquitto/config/mosquitto.conf && \
    echo "protocol mqtt" >> /mosquitto/config/mosquitto.conf && \
    echo "listener 9001" >> /mosquitto/config/mosquitto.conf && \
    echo "protocol websockets" >> /mosquitto/config/mosquitto.conf && \
    echo "allow_anonymous true" >> /mosquitto/config/mosquitto.conf && \
    echo "persistence true" >> /mosquitto/config/mosquitto.conf && \
    echo "persistence_location /mosquitto/data/" >> /mosquitto/config/mosquitto.conf

EXPOSE 1883 9001


