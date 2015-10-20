
import argparse
import re

def autocomplete_arguments(args, arg_acquisition_methods):
    parser = argparse.ArgumentParser(description='parse for --complete flag')
    #subparsers = parser.add_subparsers()
    #subparsers.add_parser('autocompletion_parser')
    #subparsers.add_parser('main_parser')
    parser.add_argument('--complete', action='store_true', help=argparse.SUPPRESS)
    for (name,method) in arg_acquisition_methods:
        arg_name = name.replace("?", "")
        if arg_name != name:
            parser.add_argument(arg_name, nargs='?', action='store')
        else:
            parser.add_argument(arg_name, action='store')

    parse_result = parser.parse_args(args)
    if not parse_result.complete:
        return parse_result

    result_dict = vars(parse_result)

    # Call the function of the first argument containing None
    for (name,method) in arg_acquisition_methods:
        arg_name = name.replace("?", "")
        if result_dict[arg_name] == None:
            print method(parse_result)
            break
    return parse_result
