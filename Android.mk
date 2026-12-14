#
# Copyright (C) 2026 The Android Open Source Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

ifeq ($(TARGET_DEVICE),bach)

BACH_VENDOR_DIRS := $(addprefix $(TARGET_OUT_VENDOR)/,dsp firmware_mnt)
$(BACH_VENDOR_DIRS):
	@mkdir -p $@

$(TARGET_ROOT_OUT)/dsp:
	@mkdir -p $(dir $@)
	$(hide) ln -sfn /vendor/dsp $@

$(TARGET_ROOT_OUT)/firmware:
	@mkdir -p $(dir $@)
	$(hide) ln -sfn /vendor/firmware_mnt $@

$(TARGET_OUT_PRODUCT)/etc/acdbdata:
	@mkdir -p $(dir $@)
	$(hide) ln -sfn /produce/etc/acdbdata $@

$(TARGET_OUT_ETC)/firmware:
	@mkdir -p $(dir $@)
	$(hide) ln -sfn /vendor/firmware $@

ALL_DEFAULT_INSTALLED_MODULES += \
    $(BACH_VENDOR_DIRS) \
    $(TARGET_ROOT_OUT)/dsp \
    $(TARGET_ROOT_OUT)/firmware \
    $(TARGET_OUT_PRODUCT)/etc/acdbdata \
    $(TARGET_OUT_ETC)/firmware

endif
