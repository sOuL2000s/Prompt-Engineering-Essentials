# The Ultimate Dual-Boot Guide: Windows 10 & Pop!_OS
**Customized for: Souparna Paul**
**System Specs:** Gigabyte H110M-S2 | Intel 7th Gen | NVIDIA GTX 1650 | 8GB RAM | 240GB SSD + 1TB HDD

---

## 📋 Table of Contents
1. [Introduction & Philosophy](#introduction)
2. [Phase 1: Pre-Installation & Data Safety](#phase-1)
3. [Phase 2: Creating the Universal Bootable USB (Ventoy)](#phase-2)
4. [Phase 3: BIOS/UEFI Configuration (The Foundation)](#phase-3)
5. [Phase 4: Installing Windows 10 (The First Half)](#phase-4)
6. [Phase 5: Windows Post-Install Prep (Crucial)](#phase-5)
7. [Phase 6: Installing Pop!_OS (The Second Half)](#phase-6)
8. [Phase 7: Finalizing the Dual-Boot Menu](#phase-7)
9. [Phase 8: Post-Installation Optimizations](#phase-8)
10. [Phase 9: Accessing the 1TB Shared Warehouse](#phase-9)
11. [Troubleshooting & Common Issues](#troubleshooting)

---

## 1. Introduction & Philosophy <a name="introduction"></a>
This guide is designed to give you a "clean slate" system. We will be installing Windows 10 first (because it is "selfish" and likes to overwrite bootloaders) and Pop!_OS second (because it is "polite" and handles dual-booting better). We will split your 240GB SSD into two halves and use your 1TB HDD as a shared storage "warehouse" for both systems.

---

## Phase 1: Pre-Installation & Data Safety <a name="phase-1"></a>
**⚠️ DO NOT SKIP THIS.**
1.  **Backup Everything:** Move all important files from your SSD (C: Drive) to your 1TB HDD (D: Drive) or an external drive. **The SSD will be completely wiped.**
2.  **Disconnect the HDD (Optional but Recommended):** If you want to be 100% safe, physically unplug the SATA cable from your 1TB HDD before starting. This prevents accidental formatting of your data drive. You can plug it back in after both OSes are installed.
3.  **Check Hardware:** Ensure your PC is plugged into a stable power source.

---

## Phase 2: Creating the Universal Bootable USB (Ventoy) <a name="phase-2"></a>
Instead of making two separate USBs, we will use **Ventoy**, which allows you to just "drop" ISO files onto a single drive.

1.  **Download Ventoy:** Get `ventoy-x.x.xx-windows.zip` from [Ventoy.net](https://www.ventoy.net/en/download.html).
2.  **Prepare the USB:**
    *   Insert a 16GB+ USB drive.
    *   Run `Ventoy2Disk.exe`.
    *   Select your USB drive and click **Install**. (This wipes the USB).
3.  **Download the ISOs:**
    *   **Windows 10:** Use the [Media Creation Tool](https://www.microsoft.com/software-download/windows10) to download the **ISO file** (not "Flash Drive").
    *   **Pop!_OS:** Download the **NVIDIA Edition** from [System76](https://pop.system76.com/).
4.  **Copy to USB:** Simply drag and drop both `.iso` files into the main partition of your USB drive.

---

## Phase 3: BIOS/UEFI Configuration <a name="phase-3"></a>
For your **Gigabyte H110M-S2**, restart and tap `Del` repeatedly to enter BIOS.

1.  **Load Optimized Defaults:** Press `F7` to ensure a clean start.
2.  **BIOS Features Tab:**
    *   **Windows 8/10 Features:** Set to **Windows 8/10**.
    *   **CSM Support:** Set to **Disabled**. (Crucial for UEFI dual-boot).
3.  **Peripherals Tab:**
    *   **SATA Mode Selection:** Set to **AHCI**.
4.  **Boot Tab:**
    *   **Secure Boot:** Set to **Disabled**.
    *   **Fast Boot:** Set to **Disabled**.
5.  **Save & Exit:** Press `F10` and Enter.

---

## Phase 4: Installing Windows 10 (The First Half) <a name="phase-4"></a>
1.  **Boot from USB:** Tap `F12` during startup and select your USB (UEFI option).
2.  **Ventoy Menu:** Select the Windows 10 ISO.
3.  **Initial Setup:**
    *   Select Language/Keyboard -> **Install Now**.
    *   Click **"I don't have a product key"** (you can activate later).
    *   Select **Windows 10 Pro** (or your preferred version).
4.  **Installation Type:** Select **"Custom: Install Windows only (advanced)"**.
5.  **Partitioning (The Critical Step):**
    *   You will see "Drive 0" (your SSD).
    *   **Delete every partition** on Drive 0 until it says "Drive 0 Unallocated Space (223.6 GB)".
    *   Click **New**.
    *   In the Size box, enter **122880** (This is exactly 120GB). Click **Apply**.
    *   Windows will say it needs to create extra partitions. Click **OK**.
    *   You should now see:
        *   Partition 1: Recovery
        *   Partition 2: System (EFI)
        *   Partition 3: MSR (Reserved)
        *   Partition 4: Primary (approx 119GB)
        *   **Unallocated Space: approx 103GB** (Leave this alone! This is for Pop!_OS).
6.  **Install:** Select **Partition 4** and click **Next**.
7.  **Finish Setup:** Follow the on-screen prompts (Region, User Account, Privacy settings).

---

## Phase 5: Windows Post-Install Prep (Crucial) <a name="phase-5"></a>
Before installing Linux, you must "tame" Windows so it doesn't lock the hardware.

1.  **Disable Fast Startup:**
    *   Search for "Control Panel" -> Power Options.
    *   Click "Choose what the power buttons do".
    *   Click "Change settings that are currently unavailable".
    *   **Uncheck** "Turn on fast startup". Click Save.
2.  **Disable Hibernation:**
    *   Right-click Start -> Command Prompt (Admin) or PowerShell (Admin).
    *   Type: `powercfg -h off` and press Enter.
3.  **Update Drivers:** Run Windows Update to get basic drivers for your H110M board.

---

## Phase 6: Installing Pop!_OS (The Second Half) <a name="phase-6"></a>
1.  **Boot from USB:** Tap `F12` and select your USB.
2.  **Ventoy Menu:** Select the Pop!_OS ISO.
3.  **Live Environment:** Select "Try Demo Mode" or just proceed with the installer.
4.  **Installer Steps:**
    *   Select Language and Keyboard Layout.
    *   Select **"Custom (Advanced)"** installation. Click **Modify Partitions**.
5.  **GParted (Partition Manager):**
    *   A window called GParted will open.
    *   Find the **Unallocated Space** (the ~103GB we left earlier).
    *   Right-click it -> **New**.
    *   **Size:** 512 MiB | **File System:** fat32 | **Label:** BOOT. Click Add.
    *   Right-click remaining space -> **New**.
    *   **Size:** 8192 MiB (8GB) | **File System:** linux-swap. Click Add.
    *   Right-click remaining space -> **New**.
    *   **Size:** All remaining | **File System:** ext4 | **Label:** ROOT. Click Add.
    *   Click the **Checkmark (Apply)** in the toolbar. Close GParted.
6.  **Assigning Partitions in Installer:**
    *   Back in the Pop!_OS installer, you will see your new partitions.
    *   **The 512MB FAT32:** Click it -> Toggle "Use partition" -> Use as: **/boot/efi**.
    *   **The 8GB Swap:** Click it -> Toggle "Use partition" -> Use as: **Swap**.
    *   **The ~94GB Ext4:** Click it -> Toggle "Use partition" -> Use as: **Root (/)**.
    *   Click **Erase and Install** (Don't worry, it only erases these specific partitions).
7.  **User Setup:** Create your username and password.

---

## Phase 7: Finalizing the Dual-Boot Menu <a name="phase-7"></a>
Pop!_OS uses `systemd-boot` instead of GRUB. By default, it might boot straight into Pop!_OS.

1.  **The "Spacebar" Trick:** When you turn on the PC, immediately start tapping the **Spacebar**. A menu will appear allowing you to choose between Pop!_OS and Windows Boot Manager.
2.  **Make the Menu Permanent:**
    *   In Pop!_OS, open the Terminal.
    *   Type: `sudo apt install nautilus-admin` (optional, for GUI) or just use terminal:
    *   Type: `sudo nano /boot/efi/loader/loader.conf`
    *   Add a line: `timeout 5`
    *   Press `Ctrl+O`, `Enter`, `Ctrl+X`.
    *   Now the menu will show for 5 seconds every time you boot.

---

## Phase 8: Post-Installation Optimizations <a name="phase-8"></a>

### In Windows:
*   **NVIDIA Drivers:** Download from NVIDIA's website for your GTX 1650.
*   **Motherboard Drivers:** Visit Gigabyte's site for H110M-S2 audio/LAN drivers if needed.

### In Pop!_OS:
*   **Update:** `sudo apt update && sudo apt upgrade -y`
*   **Check GPU:** Open "Settings" -> "About" to see if "NVIDIA GeForce GTX 1650" is listed.
*   **Install Essentials:**
    *   `sudo apt install build-essential git curl`
    *   Install VS Code from the Pop!_Shop.

---

## Phase 9: Accessing the 1TB Shared Warehouse <a name="phase-9"></a>
Your 1TB HDD is the bridge between both worlds.

1.  **Format as NTFS:** In Windows, ensure the 1TB drive is formatted as NTFS.
2.  **Auto-Mount in Pop!_OS:**
    *   Open the app **"Disks"**.
    *   Select your 1TB HDD.
    *   Click the "Additional Partition Options" (gears icon) -> **Edit Mount Options**.
    *   Turn off "User Session Defaults".
    *   Ensure "Mount at system startup" is checked.
    *   Set the Mount Point to something like `/mnt/Warehouse`.
3.  **Permissions:** If you can't write to it, run:
    `sudo chown -R $USER:$USER /mnt/Warehouse`

---

## Troubleshooting & Common Issues <a name="troubleshooting"></a>

**Q: Windows time is wrong after switching from Linux.**
*   **Fix:** In Pop!_OS terminal, run: `timedatectl set-local-rtc 1 --adjust-system-clock`. This makes Linux use the same time format as Windows.

**Q: I can't see my 1TB drive in Linux.**
*   **Fix:** Ensure "Fast Startup" is disabled in Windows. If Windows hibernates, it "locks" the drive, and Linux will refuse to mount it to prevent data corruption.

**Q: The PC boots straight to Windows.**
*   **Fix:** Enter BIOS -> Boot Tab -> Move "Pop!_OS" or "Linux Firmware" to the top of the Boot Priority list.

**Q: My screen is flickering or low resolution in Linux.**
*   **Fix:** Ensure you downloaded the **NVIDIA** version of Pop!_OS. If you did, try reinstalling drivers: `sudo apt install --reinstall pop-desktop`.

---
**Congratulations, Souparna! You now have a perfectly tuned, professional-grade Dual Boot system.**
