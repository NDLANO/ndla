from __future__ import print_function
import datetime
from time import time
import os
import sys
from settings import logger

class cd:
    def __init__(self, path, verbose=False, create_if_not_exists=False):
        self.verbose = verbose
        self.create_if_not_exists = create_if_not_exists
        self.path = os.path.expanduser(path)

    def __exit__(self, etype, value, traceback):
        if self.verbose:
            logger.info(u"Leaving directory {}".format(self.path))
        os.chdir(self.old_path)

    def __create_if_not_exists(self):
        if not os.path.exists(self.path):
            os.makedirs(self.path)

    def __enter__(self):
        if self.verbose:
            logger.info(u"Entering directory {}".format(self.path))
        if self.create_if_not_exists:
            self.__create_if_not_exists()

        self.old_path = os.getcwd()
        os.chdir(self.path)

class ProgressReport:
    def __init__(self, print_progress_for_every_n_item=10):
        self.__items_processed = 0

        self.__print_progress_for_every_n_item = print_progress_for_every_n_item
        self.__last_status_print = 0

    def __finished(self):
        return self.__items_processed >= self.__total_num_items

    def __update_progress(self, items_processed):
        self.__items_processed += items_processed

        self.__last_status_print += items_processed
        if self.__last_status_print >= self.__print_progress_for_every_n_item or self.__finished():
            self.__last_status_print = 0
            logger.info("{}".format(self))

    def __processed_one(self):
        self.__update_progress(1)

    def __call__(self, items):
        self.__total_num_items = len(items)

        self.__start = time()
        for item in items:
            yield item
            self.__processed_one()

    def __str__(self):
        duration = time() - self.__start
        tempo = self.__items_processed / duration
        estimate = datetime.datetime.now() + datetime.timedelta(seconds=((self.__total_num_items - self.__items_processed) / tempo))

        if self.__finished():
            return "Imported {} items in {:.1f} seconds. Finished on {}".format(self.__total_num_items, duration, datetime.datetime.now())

        return "Imported {}/{} items in {:.1f} seconds. {:.2f} items per second. Estimated end time is {}".format(self.__items_processed,
                                                                                                                  self.__total_num_items,
                                                                                                                  duration,
                                                                                                                  tempo,
                                                                                                                  estimate)


# prints a bullet list to stream from a list.
# The list can contain other lists. These will be printed as nested bullet lists
#
# f.ex print_bullet_list(["hi", ["hello", "bye", ["still there?"]], "hello?"]) will print
# * hi
#     * hello
#     * bye
#         * still there?
# * hello?
def print_bullet_list(lst, stream=sys.stdout, bullet_string=u"* ", depth=0):
    for ent in lst:
        if isinstance(ent, list):
            print_bullet_list(ent, stream=stream, bullet_string=bullet_string, depth=depth + 1)
            continue

        bullet_point = u"{indent}{bullet}{data}".format(indent=u" " * (depth * 4), bullet=bullet_string, data=ent)
        print(bullet_point.encode("utf-8"), file=stream)

def ndla_frontend_host():
    env = os.environ.get("NDLA_ENVIRONMENT", "local")
    return "ndla.no" if env == "prod" else "www.{}.api.ndla.no".format(env)

def fail_with_message(msg):
    logger.error(msg)
    sys.exit(1)
