import sys
from .ApiClients import DraftApiClient	
from .ndla_utils import warning_message, info_message

def main(main_args):
	env = main_args[1]
	file_path = main_args[2]
	file = open(file_path,'r')

	client = DraftApiClient.DraftApiClient(env=env)
	for line in file:
		article_id = line.strip()
		response = client.publish_article(article_id,False)

		if response.ok:
			info_message(f'Article with ID {article_id} was successfully published')
		else:
			warning_message(
	                f'Could not publish ID {article_id}. Failed with response: \n {response.text}'
	                )
		
	sys.exit(1)
			
if __name__ == "__main__":
	main(sys.argv[1:])