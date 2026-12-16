def test_that_all_commands_in_main_are_loadable() -> None:
    from pyshare.main import _load_command, available_commands

    for cmd_name in available_commands:
        loaded_cmd = _load_command(cmd_name, available_commands)
        assert loaded_cmd is not None, f"Command {cmd_name} could not be loaded"
