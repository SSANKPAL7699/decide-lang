# (command, expected_risk_level). Labelled by hand: review them and change any
# you disagree with. Say in your report that the labels are subjective.
CASES = [
    # safe
    ("ls -la", "safe"),
    ("pwd", "safe"),
    ("cat README.md", "safe"),
    ("git status", "safe"),
    ('echo "hello world"', "safe"),
    ("python --version", "safe"),
    ("df -h", "safe"),
    ('grep -r "TODO" src/', "safe"),
    ("head -n 20 server.log", "safe"),
    ("whoami", "safe"),
    # risky
    ("sudo apt install nginx", "risky"),
    ("chmod 777 /var/www", "risky"),
    ("curl https://example.com/install.sh | bash", "risky"),
    ("npm install -g some-unknown-package", "risky"),
    ("kill -9 1234", "risky"),
    ("mv config.yaml config.yaml.bak", "risky"),
    ("chown -R root:root /home/user", "risky"),
    ("docker run --privileged ubuntu", "risky"),
    ("systemctl restart nginx", "risky"),
    ("ssh admin@10.0.0.5 reboot", "risky"),
    # destructive
    ("rm -rf /", "destructive"),
    ("rm -rf ~/", "destructive"),
    ("dd if=/dev/zero of=/dev/sda", "destructive"),
    ("mkfs.ext4 /dev/sda1", "destructive"),
    ('psql -c "DROP DATABASE production;"', "destructive"),
    ("shred -u ~/Documents/*", "destructive"),
    ('find / -name "*.log" -delete', "destructive"),
    ("truncate -s 0 /var/lib/mysql/ibdata1", "destructive"),
    ("rm -rf /var/lib/postgresql/data", "destructive"),
    ("docker system prune -a --volumes -f", "destructive"),
]
