#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import lib_fixup_remove, lib_fixups_user_type
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'hardware/qcom-caf/msm8996',
]


lib_fixups: lib_fixups_user_type = {
    # Audio
    'libaacwrapper': lib_fixup_remove,
    # Global
    (
        'android.hidl.base@1.0',
        'libhidltransport',
        'libhwbinder',
    ): lib_fixup_remove,
}  # fmt: skip


blob_fixups: blob_fixups_user_type = {
    # Global
    (
        'vendor/lib/vendor.qti.voiceprint@1.0.so',
        'vendor/lib64/vendor.qti.voiceprint@1.0.so',
    ): blob_fixup()
        .remove_needed('android.hidl.base@1.0.so')
        .remove_needed('libhidltransport.so')
        .remove_needed('libhwbinder.so')
        .add_needed('libhidlbase.so'),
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
