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
    locale-gen "en_GB.UTF-8"
    timedatectl set-timezone Europe/Oslo
    sudo apt-get -y install ntp
}

# Assumes username passed as the first argument
setup_users()
{
    username="${1:-ndla}"

    adduser --disabled-password --ingroup sudo --gecos "" $username
    echo "$username:***REMOVED***" | chpasswd
    mkdir /home/$username/.ssh
    cat <<EOF > /home/$username/.ssh/authorized_keys
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBCh/ojGc/5mX9iN4mVe84k6zAsZUSn2Mv0R2dOiDo7+i+dqyqcrxEe1J6pH/2Cdzhv/NyLddAVsxDFXE39SoJ3I= rst@rune-storlpas-macbook-pro.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBElWGWKA9/FGK1QsmSgviQS4Trq94rkPNfv81/ZNleaGV9EwqaLcb/6zhlEhvkGgR+c5BFO79O3S0yN5zV13PfA= henrik@Henriks-MacBook-Pro-2.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBD/Su0yXn7SgrZj/OMWQHBEQqTyScQyj/AcvJqJaVws7eS6vQVnLrA7XpQHzkybSt3heu6IDA1Y4J8U7Sw7N6co= Remi@Remis-MacBook-Pro.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBO2qrNxGYTckF/rDpmhuJByvhDNI9MAAJ+naFz9EOORog9NLb/cJDPz4CWDrLOn2SrGuMuG2vCAqH6e0xlqSIAQ= oma@oma-mac.local
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBIjMmHc3Z8PgJmDI1/2/B+76rTJn0A33RyCP9UMtrgyAjAvmblcs0USs31dc529W1uRSg4odi5+orUQmqbsdobc= kes@localhost
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBA7kTK8ZlWxuCYOyR38ouNdig5NNWH/UoGTsu78rJR46LBkIlns9yrp0duQ1zJg36OKiIdPsU8rRb1VG7sF+dMA= chrpeter@Christians-MacBook-Pro.local
EOF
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
