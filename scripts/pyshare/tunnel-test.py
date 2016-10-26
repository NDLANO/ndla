#!/usr/bin/env python

from ssh import get_servers
from random import randint
from subprocess import Popen
from time import sleep
import os
import signal

class NDLASSHTunnel:
    def __init__(self, env, service_name, remote_bind_addres, remote_bind_port):
        all_servers = get_servers(env, True)
        servers = filter(lambda x: service_name.lower() in x["name"].lower(), all_servers)
        jumpserver = filter(lambda x: "jumpserver" in x["name"].lower(), all_servers)

        if len(servers) < 1 or len(jumpserver) < 1:
            raise Exception("Could not find servers (%d) or jumpserver (%d)" % (len(servers), len(jumpserver)))

        self.local_bind_address = "localhost"
        self.local_bind_port = randint(20000, 40000)
        jumpserver = jumpserver[0]

        self.ssh_command = ["ssh", "-N"] + \
                           ["-L", "%s:%d:%s:%d" % (self.local_bind_address, self.local_bind_port, remote_bind_addres, remote_bind_port)] + \
                           ["-o", "ProxyCommand ssh ndla@{} nc -w 1 %h 22".format(jumpserver["public_ip"]),
                            "ndla@{}".format(servers[0]["private_ip"])]

    def _start(self):
        self.proc = Popen(self.ssh_command, stdout=open(os.devnull, "w"), stderr=open(os.devnull, "w"))
        sleep(1.0)
        return self

    def __enter__(self):
        return self._start()

    def __exit__(self, exc_type, exc_value, traceback):
        os.kill(self.proc.pid, signal.SIGINT)
