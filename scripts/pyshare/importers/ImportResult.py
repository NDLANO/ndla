# coding:utf-8

class ImportResult:
    def __init__(self, result_file, exceptions_file, import_name, no_imported=0, no_failed=0):
        self._result_file = result_file
        self._exceptions_file = exceptions_file

        self._no_imported = no_imported
        self._no_failed = no_failed

        self.name = import_name

    @property
    def no_imported(self):
        return self._no_imported

    @property
    def no_failed(self):
        return self._no_failed

    def update_imported(self, no):
        self._no_imported += no

    def update_failed(self, no):
        self._no_failed += no

    def __str__(self):
        return "Importerte noder i {}: {}/{}".format(self.name, self.no_imported, self.no_imported + self.no_failed)

