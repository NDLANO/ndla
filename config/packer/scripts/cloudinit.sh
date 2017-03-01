#!/bin/sh
#
# Script used to initialize a component AMI

setup_autoupgrades() {
    sudo apt-get -y install unattended-upgrades

    sudo cat <<EOF > /etc/apt/apt.conf.d/50unattended-upgrades
Unattended-Upgrade::Allowed-Origins {
        "Ubuntu trusty-security";
//      "Ubuntu trusty-updates";
};

// Automatically reboot *WITHOUT CONFIRMATION*
//  if the file /var/run/reboot-required is found after the upgrade
Unattended-Upgrade::Automatic-Reboot "true";

// If automatic reboot is enabled and needed, reboot at the specific
// time instead of immediately
//  Default: "now"
Unattended-Upgrade::Automatic-Reboot-Time "02:00";
EOF

    sudo cat <<EOF > /etc/apt/apt.conf.d/20auto-upgrades
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF

    sudo service unattended-upgrades restart
}

setup_codedeploy() {
    sudo apt-get -y update
    sudo apt-get -y install python-pip
    sudo apt-get -y install ruby2.3
    sudo apt-get -y install wget
    sudo sudo wget https://aws-codedeploy-eu-central-1.s3.amazonaws.com/latest/install
    sudo chmod +x ./install
    sudo ./install auto
    sudo service codedeploy-agent stop
}

# Assumes username passed as the first argument
setup_docker() {
    username=$1

    sudo apt-get install apt-transport-https ca-certificates

    # Legg inn ekstra docker-repo i apt
    sudo apt-key adv --keyserver hkp://p80.pool.sks-keyservers.net:80 --recv-keys 58118E89F3A912897C070ADBF76221572C52609D
    sh -c "echo deb https://apt.dockerproject.org/repo ubuntu-trusty main > /etc/apt/sources.list.d/docker.list"

    sudo apt-get -y update

    # Driver-pakke anbefalt for docker
    sudo apt-get install linux-image-extra-$(uname -r) linux-image-extra-virtual
    sudo apt-get -y install docker-engine
    sudo apt-get -y install python-pip
    sudo pip install --upgrade pip
    sudo pip install -U docker-compose

    sudo usermod -aG docker $username

    # Credentials til dockerhub
    sudo mkdir /home/$username/.docker
    sudo chmod -R 700 /home/$username/.docker
    sudo chown -R $username /home/$username/.docker
    sudo chgrp -R $username /home/$username/.docker
    sudo -u $username cat <<EOF > /home/$username/.docker/config.json
{
	"auths": {
		"https://index.docker.io/v1/": {
			"auth": "***REMOVED***",
			"email": "ndla@knowit.no"
		}
	}
}
EOF
}

setup_loggly() {
    sudo cat <<'EOF' > /etc/rsyslog.d/22-loggly.conf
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
    sudo locale-gen "en_GB.UTF-8"
    sudo timedatectl set-timezone Europe/Oslo
    sudo apt-get -y install ntp
}

# Assumes username passed as the first argument
setup_users() {
    username="${1:-ndla}"

    sudo adduser --disabled-password --ingroup sudo --gecos "" $username
    echo "$username:***REMOVED***" | sudo chpasswd
    mkdir /home/$username/.ssh
    sudo cat <<EOF > /home/$username/.ssh/authorized_keys
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIKz6/wnea6NgwhrlAnxBfbHNiFh9fBI+WuVOMxphl2Ur rst@Runes-MacBook-Pro.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBElWGWKA9/FGK1QsmSgviQS4Trq94rkPNfv81/ZNleaGV9EwqaLcb/6zhlEhvkGgR+c5BFO79O3S0yN5zV13PfA= henrik@Henriks-MacBook-Pro-2.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBO2qrNxGYTckF/rDpmhuJByvhDNI9MAAJ+naFz9EOORog9NLb/cJDPz4CWDrLOn2SrGuMuG2vCAqH6e0xlqSIAQ= oma@oma-mac.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBIjMmHc3Z8PgJmDI1/2/B+76rTJn0A33RyCP9UMtrgyAjAvmblcs0USs31dc529W1uRSg4odi5+orUQmqbsdobc= kes@localhost
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBA7kTK8ZlWxuCYOyR38ouNdig5NNWH/UoGTsu78rJR46LBkIlns9yrp0duQ1zJg36OKiIdPsU8rRb1VG7sF+dMA= chrpeter@Christians-MacBook-Pro.local
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIEF7//5gjRVuqEVxkHixiD391xtRX5Iwqy31BHLoNTUQ knowITbrain@tmg.local
EOF
}


main()
{
    username="ndla"
    sudo apt-get -y update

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