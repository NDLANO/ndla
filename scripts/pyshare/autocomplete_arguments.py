
import argparse

def autocomplete_arguments(args, arg_acquisition_methods):
    parser = argparse.ArgumentParser(description='parse for --complete flag')
    parser.add_argument('--complete', action='store_true', help='completion flag')
    for (name,method) in arg_acquisition_methods:
        parser.add_argument(name, nargs='?', action='store')

    parse_result = parser.parse_args(args)
    if not parse_result.complete:
	return parse_result

    result_dict = vars(parse_result)

    # Call the function of the first argument containing None
    for (name,method) in arg_acquisition_methods:
        if result_dict[name] == None:
            print method(parse_result)
            break
    return parse_result
