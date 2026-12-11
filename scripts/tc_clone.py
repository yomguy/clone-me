#!/usr/bin/python
"""
The MIT License (MIT)
Copyright (c) 2016 Guillaume Pellerin @yomguy

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""

import os
import argparse
import platform
from pwd import getpwnam
from grp import getgrnam
from shutil import copyfile


class TelecasterClone:

    parts = [
        {"name": "root", "id": 2, "path": "/"},
        {"name": "swap", "id": 4, "path": None},
        ]

    fs_type = "ext4"

    def __init__(self, args):
        self.args = args
        self.master = args["master"]
        self.id = args["id"]
        self.id_int = int(self.id.split("-")[-1])
        self.root_dir = args["root_dir"]
        self.part_file = args["partition_file"]
        self.sync = args["sync"]
        self.format = args["format"]
        self.efi = args["efi"]
        self.disk = args["disk"]
        self.sata = args["sata"]
        self.nvme = args["nvme"]
        self.clone_dir = "/mnt/" + self.id
        # self.parts = {}
        if self.efi:
            self.parts.append({"name": "efi", "id": 1, "path": "/boot/efi/"})
        self.home = args["home"]
        if self.home:
            self.parts.append({"name": "home", "id": 5, "path": "/home/"})
        self.var = args["var"]
        if self.var:
            self.parts.append({"name": "var", "id": 3, "path": "/var/"})

        os.makedirs(self.clone_dir)

        if self.sata:
            if not self.disk:
                self.disk = "/dev/sda"
        elif self.nvme:
            if not self.disk:
                self.disk = "/dev/nvmep1n"
        else:
            raise("please set the disk argument or type (sata or nvme)")

        for part in self.parts:
            part['disk'] = self.disk + part["id"]

        print(self.parts)

    def exec(self, command):
        os.command(" ".join(command))

    def umount(self):
        for part in self.parts:
            if not part["name"] == "swap":
                command = ["umount", part[path]]
                self.exec(command)

    def format(self):
        for part in self.parts:
            if part["name"] == "swap":
                mkfs = "mkfs.swap"
            else:
                mkfs = "mkfs." + self.fs_type
            command = [mkfs, part["disk"]]
            self.exec(command)

    def mount(self):
        part = self.parts[]
        command = ["mount", self.parts["root"], self.root_dir]
        self.exec(command)
        efi_path = self.root_dir + "/boot/efi"
        if self.efi and not os.path.exists(efi_path):
            os.makedirs(efi_path)
        if self.home:
            command = ["mount", self.parts["var"], self.root_dir + "/var"]
            self.exec(command)
        if self.var:
            command = ["mount", self.parts["home"], self.root_dir + "/home"]
            self.exec(command)

    def sync(self):
        base_command = ["rsync", "-a", "--delete", "--one-file-system"]
        excludes = ["/home/*/archives/*", "/home/*/trash/*",
               "/home/*test/*", "/home/*/edit/*", "/home/*/monitor/*"]
        exclude_command = " ".join([" ".join(["--exclude", exclude]) for exclude in excludes])
        for part in partitions:
            if not part == "swap":
                print("rsyncing " + part + "...")

        path = "/"
        command = base_command + [self.master + ":" + path, self.root_dir + path]
        self.exec(command)

        if self.efi:
            print("rsyncing efi...")
            path = "/boot/efi/"
            command = base_command + [self.master + ":" + path, self.root_dir + path]

        if self.var:
            print("rsyncing var...")
            path = "/var/"
            rsync -a --one-file-system --delete $MASTER:$ROOT/var/ $CLONE
            command = base_command + [self.master + ":" + path, self.root_dir + path]

        if self.home:
            print("rsyncing home...")
            path = "/home/"
            command = base_command
                +
                + [self.master + ":" + path, self.root_dir + path]

def main():
    description ="""Clone a TeleCaster system from the network onto a fresh disk accessible from a local rescue OS"""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--master", help="master IP/DNS address", type=str)
    parser.add_argument("--id", help="ID of the new TeleCaster system", type=str)
    parser.add_argument("--root_dir", help="local root dir to sync", type=str)
    parser.add_argument("--disk", help="local disk name", type=str)
    parser.add_argument("--format", help="format the local patitions", action="store_true")
    parser.add_argument("--sync", help="force sync", action="store_true")
    parser.add_argument("--sata", help="use SATA disk", action="store_true")
    parser.add_argument("--nvme", help="use NVME disk", action="store_true")
    parser.add_argument("--efi", help="use EFI boot", action="store_true")
    parser.add_argument("--var", help="var partition", action="store_true")
    parser.add_argument("--home", help="home partition", action="store_true")
    parser.add_argument("--partition_file", nargs="?", help="path of a partition file descriptor (sdisk)")

    args = vars(parser.parse_args())
    instance = TelecasterClone(args)
    instance.run()

if __name__ == "__main__":
    if not "Linux" in platform.system():
        print "Sorry, this script in only compatible with Linux for the moment...\n"
    else:
        main()
