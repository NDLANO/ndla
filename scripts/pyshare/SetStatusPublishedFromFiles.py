import sys
from .ApiClients import DraftApiClient	

def main(main_args):
	file_path = main_args[1]
	file = open(file_path,'r')
	env = 'test'

	client = DraftApiClient.DraftApiClient(env=env)
	
	failed = []
	print(client.base_url+'/draft-api/v1/drafts/{article_id}/status/PUBLISHED')
	for id in file:
		response = client.publish_article(id.strip())
		if response.ok :
			continue
		failed.append({'id':id.strip(),'response':response.text})

	for f in failed:
		print('------------------ \n ID {} FAILED \n --------------- \n REASON: \n {}'.format(f['id'],f['response']))

	sys.exit(1)
	
if __name__ == "__main__":
	main(sys.argv[1:])