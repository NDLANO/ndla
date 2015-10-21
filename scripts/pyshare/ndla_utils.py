
import argparse
import re

def autocomplete(args, arg_acquisition_methods):
    class NonterminatingArgumentParser(argparse.ArgumentParser):
        def error(self, message):
            pass
    completion_parser = NonterminatingArgumentParser(description='parse for --complete flag', prog="ndla deploy", add_help=False)
    completion_parser.add_argument('--complete', action='store_true', help=argparse.SUPPRESS)
    deploy_parser = argparse.ArgumentParser(description='parse for program flags', prog="ndla deploy")
    deploy_parser.add_argument('--complete', action='store_true', help=argparse.SUPPRESS)
    for (name,method) in arg_acquisition_methods:
        arg_name = name.replace("?", "")
        if arg_name != name:
            completion_parser.add_argument(arg_name, nargs='?', action='store')
            deploy_parser.add_argument(arg_name, nargs='?', action='store')
        else:
            completion_parser.add_argument(arg_name, nargs='?', action='store')
            deploy_parser.add_argument(arg_name, action='store')

    completion_parse_result = completion_parser.parse_args(args)
    if not completion_parse_result.complete:
        return deploy_parser.parse_args(args)

    result_dict = vars(completion_parse_result)

    # Call the function of the first argument containing None
    for (name,method) in arg_acquisition_methods:
        arg_name = name.replace("?", "")
        if result_dict[arg_name] == None:
            print method(completion_parse_result)
            break
    return completion_parse_result
