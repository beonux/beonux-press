# Questions about Beonux

### Why try it if I already use Arch or CachyOS?

Try the way windows move. Open a third app and scroll back to the first. Your work keeps its shape. The image also separates the system files you boot from the tools you install for individual projects.

### Where do my apps go?

Start with a trusted AppImage in `~/Applications`. Apps following XDG conventions store preferences in `~/.config` and data in `~/.local/share`. For pacman or AUR builds, use an Arch Distrobox. Review packages carefully. A container can access your home directory.

### Can I go back after an update?

The goal is to start the previous system if a new boot repeatedly fails. The health check looks for the greeter and failed services. Recovery still needs a forced-failure test. Keep separate backups of personal files.

### What is missing from 0.0.1?

There is no web browser and no screen reader. NVIDIA's own driver is not included yet, and no NVIDIA card has been tried. Steam and other apps that need the older X11 display system will not open.

You cannot share your screen in a call yet, or type Chinese, Japanese or Korean. The installer and System Settings are in English only.

### Does the desktop phone home?

First-login seeding runs offline. After that, the desktop asks time servers for the time, GitHub for updates and Open-Meteo for the weather. The assistant is off until you set it up, and its model runs on your own computer. Run `ss -tulnp` and inspect outbound connections separately before making a privacy claim.

### What does post-quantum mean here?

It describes SSH key exchange with a compatible server. Check the algorithm negotiated for the connection. Other traffic, files on disk and login credentials need their own protections. See [OpenSSH’s guide](https://www.openssh.com/pq.html).
