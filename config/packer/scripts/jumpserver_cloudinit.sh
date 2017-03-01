#!/bin/bash
#
# Script used to initialize a jumpserver AMI

knowit_ip_address="***REMOVED***"

$SHELL --version

setup_ssh()
{
    username="${1:-ndla}"

    sudo sed -e '/^LogLevel/s/ .*$/ VERBOSE/' -i /etc/ssh/sshd_config # Log ssh key used
    sudo sed -e '/^PermitRootLogin/s/ .*$/ no/' -i /etc/ssh/sshd_config # Prevent root login
    sudo echo -e "\nAllowUsers ndla" >> /etc/ssh/sshd_config # Only allow login to the ndla user
    sudo service ssh restart
}

setup_time()
{
    sudo locale-gen "en_GB.UTF-8"
    sudo timedatectl set-timezone Europe/Oslo
    sudo apt-get -y install ntp
}

# Assumes username passed as the first argument
setup_users()
{
    username="${1:-ndla}"

    sudo useradd -m -G sudo -s /bin/bash $username
    echo "$username:***REMOVED***" | sudo chpasswd
    sudo mkdir /home/$username/.ssh
    sudo cat > /home/$username/.ssh/authorized_keys <<EOF
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIKz6/wnea6NgwhrlAnxBfbHNiFh9fBI+WuVOMxphl2Ur rst@Runes-MacBook-Pro.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBElWGWKA9/FGK1QsmSgviQS4Trq94rkPNfv81/ZNleaGV9EwqaLcb/6zhlEhvkGgR+c5BFO79O3S0yN5zV13PfA= henrik@Henriks-MacBook-Pro-2.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBO2qrNxGYTckF/rDpmhuJByvhDNI9MAAJ+naFz9EOORog9NLb/cJDPz4CWDrLOn2SrGuMuG2vCAqH6e0xlqSIAQ= oma@oma-mac.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBIjMmHc3Z8PgJmDI1/2/B+76rTJn0A33RyCP9UMtrgyAjAvmblcs0USs31dc529W1uRSg4odi5+orUQmqbsdobc= kes@localhost
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBA7kTK8ZlWxuCYOyR38ouNdig5NNWH/UoGTsu78rJR46LBkIlns9yrp0duQ1zJg36OKiIdPsU8rRb1VG7sF+dMA= chrpeter@Christians-MacBook-Pro.local
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIEF7//5gjRVuqEVxkHixiD391xtRX5Iwqy31BHLoNTUQ knowITbrain@tmg.local
EOF
    sudo chown -R $username.$username /home/$username
}

setup_fail2ban()
{
    sudo apt-get -y install fail2ban
    sudo sed -e "/^ignoreip =/s/ .*$/ = $knowit_ip_address\/32/" -i /etc/fail2ban/jail.conf # Prevent Knowit IP from being blocked
    sudo service fail2ban restart
}

main()
{
    username="${1:-ndla}"

    sudo apt-get update

    setup_time
    setup_users $username
    setup_ssh $username
    setup_fail2ban
}

main
