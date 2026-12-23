# Questions about Beonux

### Why try it if I already use Arch or CachyOS?

Try the way windows move. Open a third app and scroll back to the first. Your work keeps its shape. The image also separates the system files you boot from the tools you install for individual projects.

### Where do my apps go?

Start with a trusted AppImage in `~/Applications`. Apps following XDG conventions store preferences in `~/.config` and data in `~/.local/share`. For pacman or AUR builds, use an Arch Distrobox. Review packages carefully. A container can access your home directory.

### Can I go back after an update?

The goal is to start the previous system if a new boot repeatedly fails. The health check looks for the greeter and failed services. Recovery still needs a forced-failure test. Keep separate backups of personal files.

### Does the desktop phone home?

First-login seeding runs offline and makes zero network requests. The optional local AI server (`beonux-ai.service`) listens strictly on loopback (`127.0.0.1:11434`). Run `ss -tulnp` and inspect outbound connections separately before making a privacy claim.

### What does post-quantum mean here?

It describes SSH key exchange with a compatible server. Check the algorithm negotiated for the connection. Other traffic, files on disk and login credentials need their own protections. See [OpenSSH’s guide](https://www.openssh.com/pq.html).
