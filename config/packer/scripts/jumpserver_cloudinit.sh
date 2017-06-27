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
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBIjMmHc3Z8PgJmDI1/2/B+76rTJn0A33RyCP9UMtrgyAjAvmblcs0USs31dc529W1uRSg4odi5+orUQmqbsdobc= kes@localhost
ecdsa-sha2-nistp256 AAAAE2VjZHNhLXNoYTItbmlzdHAyNTYAAAAIbmlzdHAyNTYAAABBBA7kTK8ZlWxuCYOyR38ouNdig5NNWH/UoGTsu78rJR46LBkIlns9yrp0duQ1zJg36OKiIdPsU8rRb1VG7sF+dMA= chrpeter@Christians-MacBook-Pro.local
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBo4ZRe2emW8pd1nOm1iG69MMK/jWn7cc5JQygKu7T2L tmg@tmg.local
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAAB/RdLxpzjHeHVR3xs+Q+UWc3PRrijHTRgBFTU2gKYKcE6WpMvvgB4arGLtKAR9HKxVXH6GmjGhmfTF4JQXMaSo/IogXS8w8w2DArvF8iW8Xu0oZUuNbT5Y7ZGm2QD7HLALw0XjhMCDkmjQUDFPvAvhcvskDy7boK8f2HVWJZ23cmkcocN9jvZAD4fAJ+FBsOYFv2SB4WmW0xuD/hatSP1HfnjIKBTd1DOtu45tM59gopAOM74wq6f7VMV4VeNTYDmpx6E8A7z4GytQoWKoEpLrhG2rsGG3BTvJqWgBce6oqmj7JnnBLG5x4ktRCnH+jjwZ1Yuot73t/t2BcE4fY+n64DGnxB2ED0BPgWox6rgNMVSIVXnJjHQx6JsbCTwg+tjYobdmg5kTiVeH7lEGMx1i/X44/+jkr7DO+MglT9dtAw4ZmfRWTO65eBp6AIrbhKy0dwBOexMK0tx0P6FXQHX2ZNN0ahEjDtWElzYDkmulNc6CFQDRQz5q3L+my3BfFz1AYdXAvx2sawgTRyZEZt6dAJ7tWXW1/WGDobEEI0ghGdtl0Rfz3vKWzcI17JThMqfXvyZW8+K3CIteJ1+qsB8hukEIcoYYet+Mm5KCiN/d8IztUf4JxCcbKQvlLen5rszLpA9vvkHxHbE1u7Ox2ZWAVikxJ+ra+l/OF0NpooX ***REMOVED***
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQCvpYz0Oe6hWVwNGpuYG+pcgGbakkMz3d1P9/OpTCJsqqhHtCK7RImEoPSv7KaAonOH8KGF5zF+s8a/WZ1eBG1A8RzCBNkDDWcwJgDctdt/xNNIO/EwNqh+Xdh0X5EOShXvLhswVop03pEDeOIss8LEeGNr0fd9+/07Zh++CP0K7kSTCdFltGnM29CzWPqo7604IohvvUfGa0Va5/US2NYhEEMpRZUi7jn5w6CHJeIIFCosaevYqmdGaTdX8k7G8/piHjMWTWvMgmCA6P42iZBlPjTgQM0N6nSNA8FVaiFisNc6sPT1JWJWfDLk1VJllreQrE59wR2jhdryW1ilTay/ sirhaug@sirhaug-VirtualBox
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAACAQDGM/DDOZBzLZcqwWaCNb6zjgUF+B/QNydvF/OexWA9BOsvVfs0TVJ1mg2QGfHzac7yZAKXP+ZINla6BObjMRFffGGtaO0kVpYgsl8piYIbMoKYBlLyKrfTR1801xMDJGV3dI7NDJZ6oQZSs4tu3pBs6oCrsGdPL4M3Zzy3i6bWUvqbnmqmUkFDyOz9D8g5vkgwMvZn2ofUU5H0Lsdsg8h6yJ+9cV/zYYFEE6kUAJjcBj7hJMW+Ftsytc7QCddCzNoY1ntq6o9IAnYyPYhDVKLvwM3i+ibsjQj/MiDz1jRdw3lUQ6q8VlIX8JpkWHvrKpmt9EQpJU5DjewOUYEyCoWINs8K3XlOOIZ2PcxwYkk/fdFnXmvZpjtok0ANuR9f3r2UARgfwM2O+zQ7QATXQKi7FvQ5LmZirN8POKKm6Hf7H0Auf+v9PeduWJjYgM2HixOmTX4x3ksyO9NhWOv7EUodJaoBCIfSfqhtFi0zitz22IOS25bBXznx4+8oUIDdVKtCjSpkK0s5FJ16ZaqBBkTHBJMf4g0AH0PGyd5eVKyxzPTHukz37ElPPtIf4EK6BYQB8HSHzTVxMa8BF4u09IQLtYNf8Lc2wMK+MhaoXlhPxtAhMyzrArwL3UQF/kpy7ElebhAh2hDXr2fhv0Sk4n/cRVGa21uO+BArhl4ugaj2hw== kien.vu@usit.uio.no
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

    setup_time
    setup_users $username
    setup_ssh $username
    setup_fail2ban
    setup_docker
}

main
