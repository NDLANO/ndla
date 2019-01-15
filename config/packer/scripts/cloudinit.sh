#!/bin/sh
#
# Script used to initialize a component AMI

setup_autoupgrades() {
    apt-get -y install unattended-upgrades

    cat <<EOF > /etc/apt/apt.conf.d/50unattended-upgrades
Unattended-Upgrade::Allowed-Origins {
        "\${distro_id}:\${distro_codename}-security";
//      "\${distro_id}:\${distro_codename}-updates";
};

// Automatically reboot *WITHOUT CONFIRMATION*
//  if the file /var/run/reboot-required is found after the upgrade
Unattended-Upgrade::Automatic-Reboot "true";

// If automatic reboot is enabled and needed, reboot at the specific
// time instead of immediately
//  Default: "now"
Unattended-Upgrade::Automatic-Reboot-Time "02:00";
EOF

    cat <<EOF > /etc/apt/apt.conf.d/20auto-upgrades
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Download-Upgradeable-Packages "1";
APT::Periodic::AutocleanInterval "7";
APT::Periodic::Unattended-Upgrade "1";
EOF

    service unattended-upgrades restart
}

setup_codedeploy() {
    apt-get -y update
    apt-get -y install python-pip
    apt-get -y install ruby2.3
    apt-get -y install wget
    pip install -U requests
    sudo wget https://aws-codedeploy-eu-central-1.s3.amazonaws.com/latest/install
    sudo chmod +x ./install
    sudo ./install auto
    sudo service codedeploy-agent stop
    sudo cat > /etc/codedeploy-agent/conf/codedeployagent.yml << EOF
---
:log_aws_wire: false
:log_dir: '/var/log/aws/codedeploy-agent/'
:pid_dir: '/opt/codedeploy-agent/state/.pid/'
:program_name: codedeploy-agent
:root_dir: '/opt/codedeploy-agent/deployment-root'
:verbose: false
:wait_between_runs: 1
:proxy_uri:
:max_revisions: 1
EOF
    sudo chmod 644 /etc/codedeploy-agent/conf/codedeployagent.yml
}

# Assumes username passed as the first argument
setup_docker() {
    username=$1

    apt-get install -y --no-install-recommends apt-transport-https ca-certificates curl software-properties-common

    curl -fsSL https://apt.dockerproject.org/gpg | sudo apt-key add -
    add-apt-repository "deb https://apt.dockerproject.org/repo/ ubuntu-$(lsb_release -cs) main"

    apt-get -y update
    apt-get -y install docker-engine
    apt-get -y install python-pip
    sudo pip install --upgrade pip
    pip install -U docker-compose
    pip install awscli

    usermod -aG docker $username

    # Add a new config file for Docker
    sudo sh -c 'cat <<EOF > /etc/docker/daemon.json
{
    "hosts": [
        "fd://",
        "tcp://0.0.0.0:4243",
        "unix:///var/run/docker.sock"
    ]
}

EOF'

    # Remove '-H' (host) flag from the Docker daemon service file,
    # so that it doesn't collide with the above config file.
    sudo sed -i "/ExecStart=\/usr\/bin\/dockerd -H fd:/c\ExecStart=\/usr\/bin\/dockerd" /lib/systemd/system/docker.service
    sudo systemctl daemon-reload
}

setup_loggly() {
    cat <<'EOF' > /etc/rsyslog.d/22-loggly.conf
# Setup disk assisted queues
$WorkDirectory /var/spool/rsyslog # where to place spool files
$ActionQueueFileName fwdRule1     # unique name prefix for spool files
$ActionQueueMaxDiskSpace 1g       # 1gb space limit (use as much as possible)
$ActionQueueSaveOnShutdown on     # save messages to disk on shutdown
$ActionQueueType LinkedList       # run asynchronously
$ActionResumeRetryCount -1        # infinite retries if host is down

template(name="LogglyFormat" type="string"
 string="<%pri%>%protocol-version% %timestamp:::date-rfc3339% %HOSTNAME% %$!syslogtag% %procid% %msgid% [***REMOVED***@41058] %msg%\n")

#Script below will send  '/Environment/ContainerName/' in appName.
if re_match($syslogtag,'(docker)')
then
{
    set $!extract = re_extract($syslogtag,'(/[a-zA-Z0-9/-]*)',0,1,"");
    set $!syslogtag= $!extract;
}
else
    set $!syslogtag = $syslogtag;

# Send messages to Loggly over TCP using the template.
action(type="omfwd" protocol="tcp" target="logs-01.loggly.com" port="514" template="LogglyFormat")
EOF
    sudo service rsyslog restart
}

setup_ssh() {
    # Log ssh key used
    sudo sed -e '/^LogLevel/s/ .*$/ VERBOSE/' -i /etc/ssh/sshd_config
    sudo service ssh restart
}

setup_time() {
    locale-gen "en_GB.UTF-8"
    timedatectl set-timezone Europe/Oslo
    apt-get -y install ntp
}

# Assumes username passed as the first argument
setup_users() {
    username="${1:-ndla}"

    adduser --disabled-password --ingroup sudo --gecos "" $username
    echo "$username:***REMOVED***" | chpasswd
    mkdir /home/$username/.ssh
    cat <<EOF > /home/$username/.ssh/authorized_keys
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIKz6/wnea6NgwhrlAnxBfbHNiFh9fBI+WuVOMxphl2Ur rst@Runes-MacBook-Pro.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBElWGWKA9/FGK1QsmSgviQS4Trq94rkPNfv81/ZNleaGV9EwqaLcb/6zhlEhvkGgR+c5BFO79O3S0yN5zV13PfA= henrik@Henriks-MacBook-Pro-2.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBO2qrNxGYTckF/rDpmhuJByvhDNI9MAAJ+naFz9EOORog9NLb/cJDPz4CWDrLOn2SrGuMuG2vCAqH6e0xlqSIAQ= oma@oma-mac.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBA7kTK8ZlWxuCYOyR38ouNdig5NNWH/UoGTsu78rJR46LBkIlns9yrp0duQ1zJg36OKiIdPsU8rRb1VG7sF+dMA= chrpeter@Christians-MacBook-Pro.local
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAAB/RdLxpzjHeHVR3xs+Q+UWc3PRrijHTRgBFTU2gKYKcE6WpMvvgB4arGLtKAR9HKxVXH6GmjGhmfTF4JQXMaSo/IogXS8w8w2DArvF8iW8Xu0oZUuNbT5Y7ZGm2QD7HLALw0XjhMCDkmjQUDFPvAvhcvskDy7boK8f2HVWJZ23cmkcocN9jvZAD4fAJ+FBsOYFv2SB4WmW0xuD/hatSP1HfnjIKBTd1DOtu45tM59gopAOM74wq6f7VMV4VeNTYDmpx6E8A7z4GytQoWKoEpLrhG2rsGG3BTvJqWgBce6oqmj7JnnBLG5x4ktRCnH+jjwZ1Yuot73t/t2BcE4fY+n64DGnxB2ED0BPgWox6rgNMVSIVXnJjHQx6JsbCTwg+tjYobdmg5kTiVeH7lEGMx1i/X44/+jkr7DO+MglT9dtAw4ZmfRWTO65eBp6AIrbhKy0dwBOexMK0tx0P6FXQHX2ZNN0ahEjDtWElzYDkmulNc6CFQDRQz5q3L+my3BfFz1AYdXAvx2sawgTRyZEZt6dAJ7tWXW1/WGDobEEI0ghGdtl0Rfz3vKWzcI17JThMqfXvyZW8+K3CIteJ1+qsB8hukEIcoYYet+Mm5KCiN/d8IztUf4JxCcbKQvlLen5rszLpA9vvkHxHbE1u7Ox2ZWAVikxJ+ra+l/OF0NpooX ***REMOVED***
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQDJrV7GZt68aDJnDc8C2HegWjzw+pcJtB++UnnRob3gBJmRlXvrL1GVCrGoTTKItG0Ldurqbu/ZtKdk68zrRkCu7zWaJocQHa+V++zGCHBcSL+FfZjatmNA9RsxEROS3rLKZu8jcoMW9x1o20YICT+CaT+DFvRRzkF7qYCccTOfRQrjX0TqeoZC+9Kfzu9V08TZPdVX/3s+PxpcHWFFUkp67mzMcrwF6Xo2m9lUNCQOWQK6TETU+QukJIRI1AifpNDiA4SUVXAwkHVFxPt23s3L/mtEKM8Iubf6gBCeCKrTjwkxB8XBU3yChmZX6C3g01vAv/MkVbS32mym376+ga41 jonas@nattenxps
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAILOnZL5rlJFd6qZ6be12b9K/77xwkrwVBlq7xGXb3s06 ***REMOVED***
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQCmTv8dWiqU8RfBfkdF7naUvfdcePoMF8Du9XGvX7WUb/oOgrADYbXPVZxhXeDK4mtF2U7gvFR1CcL0eJqF38cMckm5J9ueNn2hi7+Z1DreBzUxDXyOuwEct6N3zdGieRD6o4OrYzFSsa4waYGbCjhTaUyF1mLgQabwHhKs4JJSpDwv5CVGdgAGofcqm1lDUirAPeKI+scjoCPagnSjxnJUq/+1e6a15i5GbjGWORBdgHbIs4Zj7hYA8jneo8C9xtaAeIymAnw34FBNTcZe25+eHj1el+7WSFgwET1yXvcaH1qb6C5GktMLERdIFwy4RVRgjWqSu1g0Fxr0aOWkSCZt ***REMOVED***
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQCeU2OQ9ovIgSXCoNIqa3rkh6ZjTawby1JNFQQRQtrHvR6L8jJK38CHB3QWPkwZZbFTk8V3Nit7/GsJdE+Ma3fhGb3tRVWFJOFA6EyJP145vCHiizoWwNKI/pJDMZioYiw6DuSoR/p+8+15DH7akdTrWBDyF+sLcJqwNSYOzc8/deTSeDioHw3GuMach2+e0WdpDaa1PdwzdOtQS7rFI1rOMLyn412wVUN0DOcKOeHdhuXSUKeBlSb3UMqBWAucLpXdMEc/t+uTbHtm4YusBgUHPSqDLwMY0905z42KNNNz9ZHLUSF//p4iDHZGCn16JKRaolKXTXzKF6P3GHU6efxr tale.prestmo@gmail.com
EOF
}


main()
{
    username="ndla"
    sudo apt-get -y update
    sudo DEBIAN_FRONTEND=noninteractive apt-get -y upgrade

    sudo apt-get install -y htop jq

    setup_time
    setup_users $username
    setup_ssh
    setup_docker $username
    setup_loggly
    setup_datadog
    setup_autoupgrades
    setup_codedeploy
}

main
