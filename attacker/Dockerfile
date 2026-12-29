FROM alpine:3.22
RUN apk add --no-cache openssh-server curl && ssh-keygen -A && adduser -D player
CMD ["sh", "-c", "echo \"player:$PLAYER_PASSWORD\" | chpasswd && exec /usr/sbin/sshd -D -e"]