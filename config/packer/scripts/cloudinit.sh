#!/bin/sh
#
# Script used to initialize a component AMI

setup_autoupgrades() {
    apt-get -y install unattended-upgrades

    cat <<EOF > /etc/apt/apt.conf.d/50unattended-upgrades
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

    cat <<EOF > /etc/apt/apt.conf.d/20auto-upgrades
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF

    service unattended-upgrades restart
}

setup_codedeploy() {
    apt-get -y update
    apt-get -y install python-pip
    apt-get -y install ruby2.3
    apt-get -y install wget
    sudo wget https://aws-codedeploy-eu-central-1.s3.amazonaws.com/latest/install
    sudo chmod +x ./install
    sudo ./install auto
    sudo service codedeploy-agent stop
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
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBIjMmHc3Z8PgJmDI1/2/B+76rTJn0A33RyCP9UMtrgyAjAvmblcs0USs31dc529W1uRSg4odi5+orUQmqbsdobc= kes@localhost
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBA7kTK8ZlWxuCYOyR38ouNdig5NNWH/UoGTsu78rJR46LBkIlns9yrp0duQ1zJg36OKiIdPsU8rRb1VG7sF+dMA= chrpeter@Christians-MacBook-Pro.local
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBo4ZRe2emW8pd1nOm1iG69MMK/jWn7cc5JQygKu7T2L tmg@tmg.local
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAAB/RdLxpzjHeHVR3xs+Q+UWc3PRrijHTRgBFTU2gKYKcE6WpMvvgB4arGLtKAR9HKxVXH6GmjGhmfTF4JQXMaSo/IogXS8w8w2DArvF8iW8Xu0oZUuNbT5Y7ZGm2QD7HLALw0XjhMCDkmjQUDFPvAvhcvskDy7boK8f2HVWJZ23cmkcocN9jvZAD4fAJ+FBsOYFv2SB4WmW0xuD/hatSP1HfnjIKBTd1DOtu45tM59gopAOM74wq6f7VMV4VeNTYDmpx6E8A7z4GytQoWKoEpLrhG2rsGG3BTvJqWgBce6oqmj7JnnBLG5x4ktRCnH+jjwZ1Yuot73t/t2BcE4fY+n64DGnxB2ED0BPgWox6rgNMVSIVXnJjHQx6JsbCTwg+tjYobdmg5kTiVeH7lEGMx1i/X44/+jkr7DO+MglT9dtAw4ZmfRWTO65eBp6AIrbhKy0dwBOexMK0tx0P6FXQHX2ZNN0ahEjDtWElzYDkmulNc6CFQDRQz5q3L+my3BfFz1AYdXAvx2sawgTRyZEZt6dAJ7tWXW1/WGDobEEI0ghGdtl0Rfz3vKWzcI17JThMqfXvyZW8+K3CIteJ1+qsB8hukEIcoYYet+Mm5KCiN/d8IztUf4JxCcbKQvlLen5rszLpA9vvkHxHbE1u7Ox2ZWAVikxJ+ra+l/OF0NpooX ***REMOVED***
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQCvpYz0Oe6hWVwNGpuYG+pcgGbakkMz3d1P9/OpTCJsqqhHtCK7RImEoPSv7KaAonOH8KGF5zF+s8a/WZ1eBG1A8RzCBNkDDWcwJgDctdt/xNNIO/EwNqh+Xdh0X5EOShXvLhswVop03pEDeOIss8LEeGNr0fd9+/07Zh++CP0K7kSTCdFltGnM29CzWPqo7604IohvvUfGa0Va5/US2NYhEEMpRZUi7jn5w6CHJeIIFCosaevYqmdGaTdX8k7G8/piHjMWTWvMgmCA6P42iZBlPjTgQM0N6nSNA8FVaiFisNc6sPT1JWJWfDLk1VJllreQrE59wR2jhdryW1ilTay/ sirhaug@sirhaug-VirtualBox
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDGM/DDOZBzLZcqwWaCNb6zjgUF+B/QNydvF/OexWA9BOsvVfs0TVJ1mg2QGfHzac7yZAKXP+ZINla6BObjMRFffGGtaO0kVpYgsl8piYIbMoKYBlLyKrfTR1801xMDJGV3dI7NDJZ6oQZSs4tu3pBs6oCrsGdPL4M3Zzy3i6bWUvqbnmqmUkFDyOz9D8g5vkgwMvZn2ofUU5H0Lsdsg8h6yJ+9cV/zYYFEE6kUAJjcBj7hJMW+Ftsytc7QCddCzNoY1ntq6o9IAnYyPYhDVKLvwM3i+ibsjQj/MiDz1jRdw3lUQ6q8VlIX8JpkWHvrKpmt9EQpJU5DjewOUYEyCoWINs8K3XlOOIZ2PcxwYkk/fdFnXmvZpjtok0ANuR9f3r2UARgfwM2O+zQ7QATXQKi7FvQ5LmZirN8POKKm6Hf7H0Auf+v9PeduWJjYgM2HixOmTX4x3ksyO9NhWOv7EUodJaoBCIfSfqhtFi0zitz22IOS25bBXznx4+8oUIDdVKtCjSpkK0s5FJ16ZaqBBkTHBJMf4g0AH0PGyd5eVKyxzPTHukz37ElPPtIf4EK6BYQB8HSHzTVxMa8BF4u09IQLtYNf8Lc2wMK+MhaoXlhPxtAhMyzrArwL3UQF/kpy7ElebhAh2hDXr2fhv0Sk4n/cRVGa21uO+BArhl4ugaj2hw== kien.vu@usit.uio.no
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
