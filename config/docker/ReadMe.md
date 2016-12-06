docker build -t test-nginx:latest .
docker save -o test-nginx.tar test-nginx:latest
gzip -f test-nginx.tar
cp test-nginx.tar.gz ../codedeploy_app/.
