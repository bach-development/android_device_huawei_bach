#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import re
from pathlib import Path

from extract_utils.file import File
from extract_utils.fixups_blob import (
    BlobFixupCtx,
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/huawei/bach',
    'hardware/qcom-caf/msm8996',
    'vendor/qcom/opensource/dataservices',
]


def blob_fixup_xml_utf8(
    ctx: BlobFixupCtx,
    file: File,
    file_path: str,
    **kwargs,
):
    text = Path(file_path).read_bytes().decode('gb2312')
    text = re.sub(
        'encoding="gb2312"', 'encoding="UTF-8"', text, flags=re.IGNORECASE
    )
    Path(file_path).write_bytes(text.encode('utf-8'))


lib_fixups: lib_fixups_user_type = {
    # DPM
    'com.qualcomm.qti.dpm.api@1.0': lambda lib, *_: f'{lib}.vendor',
    (
        'android.hidl.base@1.0',
        'libOmxCore',
        'libaacwrapper',
        'libc2dcolorconvert',
        'libdisplayconfig',
        'libgps.utils',
        'libhidltransport',
        'libhwbinder',
        'libjson',
        'libloc_core',
        'liblocation_api',
        'libmm-omxcore',
        'libril',
        'libwifi-hal-ctrl',
        'libwpa_client',
    ): lib_fixup_remove,
}


blob_fixups: blob_fixups_user_type = {
    # Audio - Effects
    'vendor/lib/soundfx/libdirac.so': blob_fixup()
        # Restore the Dirac effect descriptor flags used on Bach.
        # Before: flags = 0x03c40208
        # After: flags = 0x03740208
        .sig_replace(
            '08 02 c4 03 00 00 01 00 44 69 72 61 63 53 6f 75 6e 64',
            '08 02 74 03 00 00 01 00 44 69 72 61 63 53 6f 75 6e 64',
        ),
    # Camera - Dependencies
    'vendor/lib/libmmcamera2_sensor_modules.so': blob_fixup()
        # Load sensor configuration from the vendor partition.
        # Before: "system/etc/camera"
        # After: "vendor/etc/camera"
        .binary_regex_replace(b'system/etc/camera', b'vendor/etc/camera'),
    'vendor/lib/libmmcamera_chromaflash_hw.so': blob_fixup()
        # Load Chromaflash configuration from the vendor partition.
        # Before: "/system/etc/%s"
        # After: "/vendor/etc/%s"
        .binary_regex_replace(b'/system/etc/%s', b'/vendor/etc/%s'),
    # Camera - Configuration
    'vendor/etc/camera/camera_config.xml': blob_fixup()
        .regex_replace(r'-->\s*\Z', '-->\n<CameraConfigurationRoot>\n</CameraConfigurationRoot>\n\n'),
    (
        'vendor/etc/camera/pdafvalidation.xml',
        'vendor/etc/camera/dcsr/dcsr.xml',
        'vendor/etc/camera/smartae/default/SmartAE.xml',
        'vendor/etc/camera/hwbeauty/default/hwbeauty_params.xml',
        'vendor/etc/camera/davinci/default/hdr.xml',
        'vendor/etc/camera/davinci/default/imgproc.xml',
        'vendor/etc/camera/davinci/default/multiframe.xml',
        'vendor/etc/camera/bshutter/default/algo.xml',
        'vendor/etc/camera/bshutter/default/info.xml',
        'vendor/etc/camera/filter/filter.xml',
        'vendor/etc/camera/tracking/targettracking.xml',
        'vendor/etc/camera/tornado/default/hwsdcfg.xml',
    ): blob_fixup().call(blob_fixup_xml_utf8),
    # DRM
    'vendor/lib64/libwvhidl.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-lite.so', 'libprotobuf-cpp-lite-v29.so'),
    'vendor/etc/init/android.hardware.drm@1.2-service.widevine.rc': blob_fixup()
        .regex_replace(r'    start vendor\.move_data_sh[\s\S]*?(?=service vendor\.drm-)', '\n')
        .regex_replace('drmrpc system', 'drmrpc'),
    # Radio
    'system/etc/permissions/qti_libpermissions.xml': blob_fixup()
        .regex_replace('android.hidl.manager-V1.0-java', 'android.hidl.manager@1.0-java'),
    'vendor/lib64/libsettings.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-full.so', 'libprotobuf-cpp-full-v28.so'),
    'vendor/etc/data/dsi_config.xml': blob_fixup()
        .fix_xml(),
    'vendor/etc/data/netmgr_config.xml': blob_fixup()
        .fix_xml()
        .regex_replace(r'(<listitem name = "feero">[\s\S]*?name="iwlan_enable" type="int">\s*)1', r'\g<1>0'),
    (
        'vendor/etc/init/dataadpl.rc',
        'vendor/etc/init/dataqti.rc',
    ): blob_fixup()
        .regex_replace('/system/vendor/bin/', '/vendor/bin/')
        .regex_replace(r'(?<!\n)\Z', '\n'),
    # Time
    'vendor/etc/init/init.time_daemon.rc': blob_fixup()
        .regex_replace(r'on post-fs-data[^\n]*', 'on post-fs-data'),
}  # fmt: skip

module = ExtractUtilsModule(
    'bach',
    'huawei',
    namespace_imports=namespace_imports,
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
)

if __name__ == '__main__':
    utils = ExtractUtils.device(module)
    utils.run()
