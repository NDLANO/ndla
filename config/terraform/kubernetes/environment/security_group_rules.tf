# Tillat SSH til workerene fra Knowit Sundtkvartalet
resource "aws_security_group_rule" "worker-node-ssh-security-group-rule" {
  type              = "ingress"
  from_port         = 22
  to_port           = 22
  protocol          = "tcp"
  security_group_id = module.eks.worker_security_group_id
  cidr_blocks = [
    "***REMOVED***/32"
  ]
}

resource "aws_security_group_rule" "worker-cluster-node-ssh-security-group-rule" {
  type              = "ingress"
  from_port         = 22
  to_port           = 22
  protocol          = "tcp"
  security_group_id = module.eks_cluster.worker_security_group_id
  cidr_blocks = [
    "***REMOVED***/32"
  ]
}