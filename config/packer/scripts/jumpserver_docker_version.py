#!/usr/bin/env python

import docker
import sys
from threading import Thread
from Queue import Queue


# To be called by its own thread
def get_container(host, q):
    host_string = "tcp://{}:4243".format(host)

    try:
        client = docker.DockerClient(base_url=host_string, version="auto")
        containers = client.containers.list(filters={"status": "running"})

        # If no containers can be found, don't do anything
        if len(containers) > 0:
            # Assume only one container
            q.put((host, containers[0]), True)
            q.task_done()
    except docker.errors.DockerException as de:
        q.put((host, de), True)
        q.task_done()


def get_container_image_versions(containers):
    base_string = "{}\t{}\n"
    result = ""

    for host, container in containers:
        if type(container) is docker.errors.DockerException:
            result += base_string.format(host, "ERROR:Could not connect to docker API (Likely no access to EC2 instance due to old AMI)")
        else:
            result += base_string.format(host, container.image.attrs["RepoTags"][0])

    return result


def main(args):
    threads = []
    container_queue = Queue()

    for host in args:
        t = Thread(target=get_container, args=(host, container_queue))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    container_list = list(container_queue.queue)
    result_string = get_container_image_versions(container_list)

    # Main function must return a valid error code to Fabric.
    # Print will thus be used to 'return' the container versions.
    print result_string


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
