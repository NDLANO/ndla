#To build an AMI for component instance
packer build packer_instance-ami.json

#To build an AMI for jumpserver
packer build packer_jumpserver-ami.json

# Getting debug output in console
PACKER_LOG=1 packer build packer_jumpserver-ami.json

# Halting execution at different steps enabling manual login to instance being created
packer build -debug packer_jumpserver-ami.json
