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
from extract_utils.fixups_lib import lib_fixup_remove, lib_fixups_user_type
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'device/huawei/bach',
    'hardware/qcom-caf/msm8996',
    'vendor/qcom/opensource/commonsys-intf/display/services/config',
]


def blob_fixup_xml_utf8(
    ctx: BlobFixupCtx,
    file: File,
    file_path: str,
    **kwargs,
):
    text = Path(file_path).read_bytes().decode('gb2312')
    text = re.sub('encoding="gb2312"', 'encoding="UTF-8"', text, flags=re.IGNORECASE)
    Path(file_path).write_bytes(text.encode('utf-8'))


lib_fixups: lib_fixups_user_type = {
    # Audio
    'libaacwrapper': lib_fixup_remove,
    # GNSS
    (
        'vendor.qti.gnss@1.0',
        'vendor.qti.gnss@1.1',
        'vendor.qti.gnss@1.2',
        'vendor.qti.gnss@2.0',
        'vendor.qti.gnss@2.1',
        'vendor.qti.gnss@3.0',
    ): lambda lib, partition: f'{lib}.system' if partition == 'system' else lib,
    # Global
    (
        'android.hidl.base@1.0',
        'libhidltransport',
        'libhwbinder',
    ): lib_fixup_remove,
    # Graphics
    'libdisplayconfig': lib_fixup_remove,
    # Wi-Fi Display
    (
        'libmmosal',
        'vendor.qti.hardware.wifidisplaysession@1.0',
    ): lambda lib, partition: f'{lib}.vendor' if partition == 'vendor' else lib,
}  # fmt: skip


blob_fixups: blob_fixups_user_type = {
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
    # Camera - Dependencies
    (
        'vendor/lib/libjpegdhw.so',
        'vendor/lib/libjpegdmahw.so',
        'vendor/lib/libjpegehw.so',
        'vendor/lib/libmmcamera_cac3_lib.so',
        'vendor/lib/libmmcamera_dbg.so',
        'vendor/lib/libmmcamera_gc2365_chicony_cifg2xx_pad.so',
        'vendor/lib/libmmcamera_gc5025_kingcome_selina.so',
        'vendor/lib/libmmcamera_hdr_gb_lib.so',
        'vendor/lib/libmmcamera_hi843_qtech_fh843_pad.so',
        'vendor/lib/libmmcamera_hi843_synology_1p0j0_pad.so',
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
        'vendor/lib/libqomx_jpegdec.so',
        'vendor/lib/libqomx_jpegenc.so',
        'vendor/lib/libqomx_jpegenc_pipe.so',
        'vendor/lib64/libmmcamera_dbg.so',
        'vendor/lib64/libmmcamera_tintless_bg_pca_algo.so',
    ): blob_fixup().add_needed('liblog.so'),
    'vendor/lib/libmmcamera2_sensor_modules.so': blob_fixup()
        # Load sensor configuration from the vendor partition.
        # Before: "system/etc/camera"
        # After: "vendor/etc/camera"
        .binary_regex_replace(b'system/etc/camera', b'vendor/etc/camera')
        .add_needed('liblog.so'),
    'vendor/lib/libmmcamera2_stats_modules.so': blob_fixup()
        .replace_needed('libandroid.so', 'libsensorndkbridge.so')
        .add_needed('libcamera_shim.bach.so')
        .remove_needed('libgui.so'),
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
        .replace_needed('libGLESv2.so', 'libGLESv3.so')
        .add_needed('libcamera_shim.bach.so')
        .remove_needed('libgui.so'),
    # DRM - Widevine
    'vendor/lib64/libwvhidl.so': blob_fixup()
        .replace_needed('libprotobuf-cpp-lite.so', 'libprotobuf-cpp-lite-v29.so')
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so')
        .add_needed('libhidlbase.so'),
    # Fingerprint
    'vendor/lib64/hw/fingerprint.qcom.so': blob_fixup()
        .add_needed('libcutils_shim.bach.so')
        .add_needed('liblog.so'),
    'vendor/lib64/lib_fpc_tac_shared.so': blob_fixup().add_needed('liblog.so'),
    # GNSS
    'system/lib64/liblocationservice_jni.so': blob_fixup()
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so')
        .add_needed('libhidlbase.so')
        .clear_symbol_version('jniLogException')
        .clear_symbol_version('jniRegisterNativeMethods')
        .clear_symbol_version('jniThrowException'),
    'system/lib64/libxt_native.so': blob_fixup()
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so')
        .add_needed('libhidlbase.so')
        .clear_symbol_version('jniRegisterNativeMethods'),
    'vendor/bin/lowi-server': blob_fixup()
        .replace_needed('libwpa_client.so', 'libwpa_client-v29.so'),
    # Global
    (
        'system/lib/libbtconfigstore.so',
        'system/lib64/libbtconfigstore.so',
        'system/lib64/vendor.qti.gnss@1.0.so',
        'system/lib64/vendor.qti.gnss@1.1.so',
        'system/lib64/vendor.qti.gnss@1.2.so',
        'system/lib64/vendor.qti.gnss@2.0.so',
        'system/lib64/vendor.qti.gnss@2.1.so',
        'system/lib64/vendor.qti.gnss@3.0.so',
        'system_ext/lib/libwfdnative.so',
        'system_ext/lib64/libwfdnative.so',
        'vendor/bin/hw/android.hardware.bluetooth@1.0-service-qti',
        'vendor/bin/hw/android.hardware.drm@1.2-service.widevine',
        'vendor/bin/hw/vendor.display.color@1.0-service',
        'vendor/bin/hw/vendor.qti.hardware.alarm@1.0-service',
        'vendor/bin/hw/vendor.qti.hardware.tui_comm@1.0-service-qti',
        'vendor/bin/mm-pp-dpps',
        'vendor/bin/slim_daemon',
        'vendor/lib/hw/android.hardware.bluetooth@1.0-impl-qti.so',
        'vendor/lib/hw/audio.bluetooth_qti.default.so',
        'vendor/lib/hw/vendor.qti.hardware.bluetooth_audio@2.0-impl.so',
        'vendor/lib/hw/vendor.qti.hardware.bluetooth_sar@1.0-impl.so',
        'vendor/lib/hw/vendor.qti.hardware.btconfigstore@1.0-impl.so',
        'vendor/lib/libbluetooth_audio_session_qti.so',
        'vendor/lib/vendor.qti.hardware.bluetooth_sar@1.0.so',
        'vendor/lib/vendor.qti.hardware.tui_comm@1.0.so',
        'vendor/lib/vendor.qti.voiceprint@1.0.so',
        'vendor/lib64/com.qualcomm.qti.ant@1.0.so',
        'vendor/lib64/hw/android.hardware.bluetooth@1.0-impl-qti.so',
        'vendor/lib64/hw/audio.bluetooth_qti.default.so',
        'vendor/lib64/hw/vendor.qti.gnss@3.0-impl.so',
        'vendor/lib64/hw/vendor.qti.hardware.alarm@1.0-impl.so',
        'vendor/lib64/hw/vendor.qti.hardware.bluetooth_audio@2.0-impl.so',
        'vendor/lib64/hw/vendor.qti.hardware.bluetooth_sar@1.0-impl.so',
        'vendor/lib64/hw/vendor.qti.hardware.btconfigstore@1.0-impl.so',
        'vendor/lib64/libSecureUILib.so',
        'vendor/lib64/libbluetooth_audio_session_qti.so',
        'vendor/lib64/libbt-hidlclient.so',
        'vendor/lib64/libsecureui.so',
        'vendor/lib64/libsecureui_svcsock.so',
        'vendor/lib64/vendor.display.color@1.0.so',
        'vendor/lib64/vendor.display.color@1.1.so',
        'vendor/lib64/vendor.display.color@1.2.so',
        'vendor/lib64/vendor.display.postproc@1.0.so',
        'vendor/lib64/vendor.qti.gnss@1.0.so',
        'vendor/lib64/vendor.qti.gnss@1.1.so',
        'vendor/lib64/vendor.qti.gnss@1.2.so',
        'vendor/lib64/vendor.qti.gnss@2.0.so',
        'vendor/lib64/vendor.qti.gnss@2.1.so',
        'vendor/lib64/vendor.qti.gnss@3.0-service.so',
        'vendor/lib64/vendor.qti.gnss@3.0.so',
        'vendor/lib64/vendor.qti.hardware.alarm@1.0.so',
        'vendor/lib64/vendor.qti.hardware.bluetooth_sar@1.0.so',
        'vendor/lib64/vendor.qti.hardware.fm@1.0.so',
        'vendor/lib64/vendor.qti.hardware.tui_comm@1.0.so',
        'vendor/lib64/vendor.qti.voiceprint@1.0.so',
    ): blob_fixup()
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so')
        .add_needed('libhidlbase.so'),
    # Graphics
    (
        'vendor/lib/egl/libGLESv1_CM_adreno.so',
        'vendor/lib/egl/libGLESv2_adreno.so',
        'vendor/lib/egl/libq3dtools_adreno.so',
        'vendor/lib/egl/libq3dtools_esx.so',
        'vendor/lib/hw/vulkan.msm8937.so',
        'vendor/lib/libCB.so',
        'vendor/lib/libc2d30_bltlib.so',
        'vendor/lib/libgsl.so',
        'vendor/lib/librs_adreno.so',
    ): blob_fixup().add_needed('libcompiler_rt.so'),
    (
        'vendor/lib/hw/vulkan.msm8937.so',
        'vendor/lib64/hw/vulkan.msm8937.so',
    ): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_acquire')
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_getNativeHandle')
        .clear_symbol_version('AHardwareBuffer_release'),
    (
        'vendor/lib/libRSDriver_adreno.so',
        'vendor/lib64/libRSDriver_adreno.so',
    ): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_getNativeHandle')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_unlock')
        .clear_symbol_version('ANativeWindowBuffer_getHardwareBuffer')
        .clear_symbol_version('ANativeWindow_cancelBuffer')
        .clear_symbol_version('ANativeWindow_dequeueBuffer')
        .clear_symbol_version('ANativeWindow_queueBuffer')
        .clear_symbol_version('ANativeWindow_release')
        .clear_symbol_version('ANativeWindow_setBuffersGeometry'),
    # Media
    'system/lib/extractors/libmmparserextractor.so': blob_fixup()
        .add_needed('libmedia_shim.bach.so'),
    # Miscellaneous
    (
        'vendor/lib/libhwlog.so',
        'vendor/lib64/libhwlog.so',
    ): blob_fixup().add_needed('libhwlog_shim.bach.so'),
    # Media - OMX - Codecs
    'vendor/lib/libswvdec.so': blob_fixup().add_needed('liblog.so'),
    # QMI
    'vendor/lib64/libpdmapper.so': blob_fixup()
        .replace_needed('libjson.so', 'libjson-v29.so'),
    # QMI - Configuration
    'system/etc/permissions/qti_libpermissions.xml': blob_fixup()
        .regex_replace('android.hidl.manager-V1.0-java', 'android.hidl.manager@1.0-java'),
    # Remote storage
    (
        'vendor/bin/rmt_storage',
        'vendor/bin/tftp_server',
        'vendor/lib/libmdmdetect.so',
        'vendor/lib64/libmdmdetect.so',
    ): blob_fixup().add_needed('liblog.so'),
    # Time
    'vendor/etc/init/init.time_daemon.rc': blob_fixup()
        .regex_replace(r'on post-fs-data[^\n]*', 'on post-fs-data'),
    # Wi-Fi - Display
    (
        'system_ext/lib/libwfdmmsrc_system.so',
        'system_ext/lib/libwfdservice.so',
        'system_ext/lib/libwfdsinksm.so',
        'system_ext/lib64/libwfdsinksm.so',
    ): blob_fixup()
        .replace_needed('libqdMetaData.so', 'libqdMetaData.system.so'),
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
