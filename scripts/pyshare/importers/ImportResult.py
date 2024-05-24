# coding:utf-8


class ImportResult:
    def __init__(
        self,
        result_file,
        exceptions_file,
        import_name,
        total_no,
        imported=None,
        failed=None,
    ):
        self._result_file = result_file
        self._exceptions_file = exceptions_file

        self._imported = imported or []
        self._failed = failed or []

        self.name = import_name
        self.total_nodes = total_no

    @property
    def no_imported(self):
        return len(self._imported)

    @property
    def no_failed(self):
        return len(self._failed)

    def get_imported(self):
        return self._imported

    def get_failed(self):
        return self._failed

    def update_imported(self, id):
        self._imported.append(id)

    def update_failed(self, id):
        self._failed.append(id)

    def __str__(self):
        return "Importerte noder i {}: {}/{}".format(
            self.name, self.no_imported, self.total_nodes
        )
