import sys
from .ApiClients import DraftApiClient	
from .ndla_utils import fail_with_message, info_message

def main(main_args):
	env = main_args[1]
	file_path = main_args[2]
	file = open(file_path,'r')

	client = DraftApiClient.DraftApiClient(env=env)
	print(file)
	for line in file:
		id = line.strip()
		response = client.publish_article(id,False)
		if response.ok:
			info_message('Article with ID {} was successfully published'.format(id))
			continue
		fail_with_message(
                'Could not publish ID {}. Failed with response: \n {}'
                .format(id,response.text))
	sys.exit(1)
		


	
if __name__ == "__main__":
	main(sys.argv[1:])
