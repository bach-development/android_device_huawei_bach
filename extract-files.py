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
    # Global
    (
        'android.hidl.base@1.0',
        'libOmxCore',
        'libaacwrapper',
        'libc2dcolorconvert',
        'libdisplayconfig',
        'libhidltransport',
        'libhwbinder',
        'libjson',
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
    # Biometrics - Fingerprint
    'vendor/lib64/hw/fingerprint.hw.ex.so': blob_fixup()
        .add_needed('libshim_fps.so'),
    # Camera - Dependencies
    'vendor/lib/libmmcamera2_sensor_modules.so': blob_fixup()
        # Load sensor configuration from the vendor partition.
        # Before: "system/etc/camera"
        # After: "vendor/etc/camera"
        .binary_regex_replace(b'system/etc/camera', b'vendor/etc/camera'),
    'vendor/lib/libmmcamera2_stats_modules.so': blob_fixup()
        .add_needed('libsensor.so'),
    'vendor/lib/libmmcamera_chromaflash_hw.so': blob_fixup()
        # Load Chromaflash configuration from the vendor partition.
        # Before: "/system/etc/%s"
        # After: "/vendor/etc/%s"
        .binary_regex_replace(b'/system/etc/%s', b'/vendor/etc/%s'),
    (
        'vendor/lib/libmmcamera_faceproc.so',
        'vendor/lib/libmmcamera_faceproc2.so',
    ): blob_fixup()
        .clear_symbol_version('__aeabi_memcpy')
        .clear_symbol_version('__aeabi_memset')
        .clear_symbol_version('__gnu_Unwind_Find_exidx'),
    'vendor/lib/libmmcamera_ppeiscore.so': blob_fixup()
        .add_needed('libshim_camera.so'),
    # Camera - Configuration
    (
        'vendor/etc/camera/bshutter/default/algo.xml',
        'vendor/etc/camera/bshutter/default/info.xml',
        'vendor/etc/camera/davinci/default/hdr.xml',
        'vendor/etc/camera/davinci/default/imgproc.xml',
        'vendor/etc/camera/davinci/default/multiframe.xml',
        'vendor/etc/camera/dcsr/dcsr.xml',
        'vendor/etc/camera/filter/filter.xml',
        'vendor/etc/camera/hwbeauty/default/hwbeauty_params.xml',
        'vendor/etc/camera/pdafvalidation.xml',
        'vendor/etc/camera/smartae/default/SmartAE.xml',
        'vendor/etc/camera/tornado/default/hwsdcfg.xml',
        'vendor/etc/camera/tracking/targettracking.xml',
    ): blob_fixup().call(blob_fixup_xml_utf8),
    'vendor/etc/camera/camera_config.xml': blob_fixup()
        .regex_replace(r'-->\s*\Z', '-->\n<CameraConfigurationRoot>\n</CameraConfigurationRoot>\n\n'),
    # DRM
    'vendor/etc/init/android.hardware.drm@1.2-service.widevine.rc': blob_fixup()
        .regex_replace(r'    start vendor\.move_data_sh[\s\S]*?(?=service vendor\.drm-)', '\n')
        .regex_replace('drmrpc system', 'drmrpc'),
    'vendor/lib64/libwvhidl.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-lite.so', 'libprotobuf-cpp-lite-v29.so'),
    # Global
    (
        'product/lib64/libdpmframework.so',
        'vendor/lib64/hw/fingerprint.msm8937.so',
    ): blob_fixup().add_needed('libshim_cutils.so'),
    (
        'vendor/bin/hw/android.hardware.bluetooth@1.0-service-qti',
        'vendor/bin/hw/android.hardware.drm@1.2-service.widevine',
        'vendor/bin/hw/vendor.display.color@1.0-service',
        'vendor/bin/hw/vendor.qti.hardware.alarm@1.0-service',
        'vendor/bin/hw/vendor.qti.hardware.perf@2.0-service',
        'vendor/bin/hw/vendor.qti.hardware.tui_comm@1.0-service-qti',
    ): blob_fixup()
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so')
        .add_needed('libhidlbase.so'),
    (
        'vendor/lib/libjpegdhw.so',
        'vendor/lib/libjpegdmahw.so',
        'vendor/lib/libjpegehw.so',
        'vendor/lib/libmmcamera2_sensor_modules.so',
        'vendor/lib/libmmcamera_cac3_lib.so',
        'vendor/lib/libmmcamera_dbg.so',
        'vendor/lib/libmmcamera_gc2365_chicony_cifg2xx_pad.so',
        'vendor/lib/libmmcamera_gc5025_kingcome_selina.so',
        'vendor/lib/libmmcamera_hdr_gb_lib.so',
        'vendor/lib/libmmcamera_hi843_qtech_fh843_pad.so',
        'vendor/lib/libmmcamera_hi843_synology_1p0j0_pad.so',
        'vendor/lib/libmmcamera_hi846_huaquan_h7b8_pad.so',
        'vendor/lib/libmmcamera_hi846_synology_1p0j0_pad.so',
        'vendor/lib/libmmcamera_imx214.so',
        'vendor/lib/libmmcamera_imx230.so',
        'vendor/lib/libmmcamera_imx258.so',
        'vendor/lib/libmmcamera_imx258_mono.so',
        'vendor/lib/libmmcamera_imx318.so',
        'vendor/lib/libmmcamera_imx386_ofilm_trt.so',
        'vendor/lib/libmmcamera_imx486_ofilm_trt.so',
        'vendor/lib/libmmcamera_imx486_sunny_trt.so',
        'vendor/lib/libmmcamera_le2464c_master_eeprom.so',
        'vendor/lib/libmmcamera_ov12870_liteon_trt.so',
        'vendor/lib/libmmcamera_ov12a10_foxconn_trt.so',
        'vendor/lib/libmmcamera_ov12a10_liteon_trt.so',
        'vendor/lib/libmmcamera_ov12a10_sunny_trt.so',
        'vendor/lib/libmmcamera_ov4688.so',
        'vendor/lib/libmmcamera_pdaf.so',
        'vendor/lib/libmmcamera_pdafcamif.so',
        'vendor/lib/libmmcamera_s5k3m2xx.so',
        'vendor/lib/libmmcamera_sp2509v_jsl_0p0j0_pad.so',
        'vendor/lib/libmmcamera_tintless_bg_pca_algo.so',
        'vendor/lib/libMpeg4SwEncoder.so',
        'vendor/lib/libqomx_jpegdec.so',
        'vendor/lib/libqomx_jpegenc.so',
        'vendor/lib/libqomx_jpegenc_pipe.so',
        'vendor/lib/libswvdec.so',
        'vendor/lib/soundfx/libdirac.so',
        'vendor/lib64/hw/fingerprint.msm8937.so',
        'vendor/lib64/lib_fpc_tac_shared.so',
        'vendor/lib64/libmmcamera_dbg.so',
        'vendor/lib64/libmmcamera_tintless_bg_pca_algo.so',
    ): blob_fixup().add_needed('liblog.so'),
    # Graphics
    (
        'vendor/lib/egl/libGLESv1_CM_adreno.so',
        'vendor/lib/egl/libGLESv2_adreno.so',
        'vendor/lib/egl/libq3dtools_adreno.so',
        'vendor/lib/egl/libq3dtools_esx.so',
        'vendor/lib/hw/vulkan.msm8937.so',
        'vendor/lib/libc2d30_bltlib.so',
        'vendor/lib/libCB.so',
        'vendor/lib/libgsl.so',
        'vendor/lib/librs_adreno.so',
    ): blob_fixup().add_needed('libcompiler_rt.so'),
    # IMS
    'system/lib64/lib-imsvideocodec.so': blob_fixup()
        .add_needed('libshim_ui.so'),
    # Media
    'system/lib/extractors/libmmparserextractor.so': blob_fixup()
        .add_needed('libshim_media.so'),
    # Miscellaneous
    (
        'vendor/lib/libhwlog.so',
        'vendor/lib64/libhwlog.so',
    ): blob_fixup().add_needed('libshim_hwlog.so'),
    # Radio
    'system/etc/permissions/qti_libpermissions.xml': blob_fixup()
        .regex_replace('android.hidl.manager-V1.0-java', 'android.hidl.manager@1.0-java'),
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
    'vendor/lib64/libsettings.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-full.so', 'libprotobuf-cpp-full-v28.so'),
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
