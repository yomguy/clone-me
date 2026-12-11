#!/bin/bash

set -e

OPTIND=1         # Reset in case getopts has been used previously in the shell.

ROOT="/"
FS_TYPE="ext4"

DISK=nvme0n1
ROOT_PART="nvme0n1p1" #20G
SWAP_PART="nvme0n1p2" #8G

while getopts m:i:p:r:s:d:f:b flag
do
    case "${flag}" in
        m) MASTER=${OPTARG};;
        i) ID=${OPTARG};;
        f) FORMAT=true;;
        r) ROOT=${OPTARG};;
        s) SYNC=true;;
        p) PARTITIONS=${OPTARG};;
        b) BACKUP=false;;
    esac
done

CLONE=/mnt/$ID

if [ ! -d $CLONE ]; then
 mkdir $CLONE
fi


if [ $PARTITIONS ]; then
    sfdisk /dev/$DISK < $PARTITIONS
fi

if [ $FORMAT ]; then
    mkfs.$FS_TYPE -q /dev/$ROOT_PART
    mkswap -q /dev/$SWAP_PART
fi


mount /dev/$ROOT_PART $CLONE

if [ $SYNC ]; then
    # CLONING
    echo "rsyncing root..."

    if [ $BACKUP ]; then
        rsync -a --delete --one-file-system $MASTER:$ROOT/root/ $CLONE/
    else
        rsync -a --delete --one-file-system $MASTER:$ROOT/ $CLONE/
    fi

    echo "rsyncing var..."
    rsync -a --delete $MASTER:$ROOT/var/ $CLONE/var/
    #rsync -a --delete $MASTER:$ROOT/var/ $CLONE/var/

    echo "rsyncing home..."
    #rsync -a --one-file-system --exclude "archives/*" --exclude "trash/*" --exclude "monitor/*" --exclude "test/*" --exclude "edit/*" $MASTER:$ROOT/home/ $CLONE/home/
    rsync -a --exclude "archives/*" --exclude "trash/*" --exclude "monitor/*" --exclude "test/*" --exclude "edit/*" $MASTER:$ROOT/home/ $CLONE/home/
fi

# FSTAB
get_uuid () {
disks=/dev/disk/by-uuid
for id in `ls $disks`; do
 part=`readlink -f $disks/$id`
 if [ $part == /dev/$1 ]; then
  echo $id
 fi
done
}

uuid=`get_uuid $ROOT_PART`
echo "UUID=$uuid    /    $FS_TYPE    defaults,errors=remount-ro    0       1" > $CLONE/etc/fstab
swap_uuid=`get_uuid $SWAP_PART`
echo "UUID=$swap_uuid    none    swap    sw    0       0" >> $CLONE/etc/fstab

echo "RESUME=UUID=$swap_uuid" > $CLONE/etc/initramfs-tools/conf.d/resume

echo $ID > $CLONE/etc/hostname
echo $ID | cut -d "-" -f 2 > $CLONE/etc/tc-id

# CHROOT
mount --bind /sys $CLONE/sys
mount --bind /proc $CLONE/proc
mount --bind /dev $CLONE/dev
mount --bind /dev/pts $CLONE/dev/pts

# GRUB EFI
chroot $CLONE apt update
chroot $CLONE grub-install /dev/$DISK
chroot $CLONE update-initramfs -u
chroot $CLONE update-grub

# UMOUNT
umount $CLONE/dev/pts
umount $CLONE/dev
umount $CLONE/proc
umount $CLONE/sys
umount $CLONE

echo "Hello world, I'm $ID cloned from $MASTER ! :)"
