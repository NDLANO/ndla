import sys
from .ApiClients import DraftApiClient	

def main(main_args):
	file_path = main_args[1]
	file = open(file_path,'r')
	env = 'test'

	client = DraftApiClient.DraftApiClient(env=env)
	
	for id in file:
		response = client.publish_article(id.strip(),False)
		if response.ok :
			continue
		print('------------------ \n ID {} FAILED \n --------------- \n REASON: \n {}'.format(id.strip(),response.text))

		

	sys.exit(1)
	
if __name__ == "__main__":
	main(sys.argv[1:])
