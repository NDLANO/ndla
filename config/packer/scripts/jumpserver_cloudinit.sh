#!/bin/bash
#
# Script used to initialize a jumpserver AMI

knowit_ip_address1="***REMOVED***"
knowit_ip_address2="***REMOVED***"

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
    apt-get -y install ntp
}

# Assumes username passed as the first argument
setup_users()
{
    username="${1:-ndla}"

    adduser --disabled-password --ingroup sudo --gecos "" $username
    echo "$username:***REMOVED***" | chpasswd
    mkdir /home/$username/.ssh
    cat > /home/$username/.ssh/authorized_keys <<EOF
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
    chown -R $username /home/$username
}

setup_fail2ban()
{
    sudo apt-get -y install fail2ban
    sed -e "/^ignoreip =/s/ .*$/ = $knowit_ip_address1\/32 $knowit_ip_address2\/32/" -i /etc/fail2ban/jail.conf # Prevent Knowit IP from being blocked
    service fail2ban restart
}

setup_docker()
{
    sudo apt-get -y install python-pip
    export LC_ALL=C
    sudo -H pip install --upgrade pip
    sudo -H pip install docker
}

main()
{
    username="${1:-ndla}"

    apt-get -y update
    sudo DEBIAN_FRONTEND=noninteractive apt-get -y upgrade

    setup_time
    setup_users $username
    setup_ssh $username
    setup_fail2ban
    setup_docker
}

main
