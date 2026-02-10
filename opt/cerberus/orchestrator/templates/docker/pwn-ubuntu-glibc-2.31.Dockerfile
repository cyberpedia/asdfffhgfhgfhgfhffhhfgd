FROM ubuntu:20.04
RUN useradd -m ctf
COPY challenge /home/ctf/challenge
USER ctf
CMD ["/home/ctf/challenge"]
