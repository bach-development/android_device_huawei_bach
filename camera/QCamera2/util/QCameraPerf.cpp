/* Copyright (c) 2015-2016, The Linux Foundation. All rights reserved.
*
* Redistribution and use in source and binary forms, with or without
* modification, are permitted provided that the following conditions are
* met:
*     * Redistributions of source code must retain the above copyright
*       notice, this list of conditions and the following disclaimer.
*     * Redistributions in binary form must reproduce the above
*       copyright notice, this list of conditions and the following
*       disclaimer in the documentation and/or other materials provided
*       with the distribution.
*     * Neither the name of The Linux Foundation nor the names of its
*       contributors may be used to endorse or promote products derived
*       from this software without specific prior written permission.
*
* THIS SOFTWARE IS PROVIDED "AS IS" AND ANY EXPRESS OR IMPLIED
* WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
* MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT
* ARE DISCLAIMED.  IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS
* BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
* CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
* SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR
* BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
* WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE
* OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN
* IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
*
*/

#define LOG_TAG "QCameraPerf"

#include "QCameraPerf.h"

#include <algorithm>
#include <android-base/properties.h>
#include <android/binder_manager.h>
#include <log/log.h>

namespace qcamera {

using aidl::android::hardware::power::Boost;
using aidl::android::hardware::power::IPower;
using aidl::android::hardware::power::Mode;

std::shared_ptr<IPower> QCameraPerfLock::getPower() {
    if (!mPower) {
        const std::string name = std::string(IPower::descriptor) + "/default";
        mPower = IPower::fromBinder(ndk::SpAIBinder(AServiceManager_checkService(name.c_str())));
    }
    return mPower;
}

int32_t QCameraPerfLock::boost(Boost type, int32_t duration) {
    if (!mEnabled || !getPower()) return -1;
    const auto status = mPower->setBoost(type, duration);
    if (!status.isOk()) {
        ALOGW("Power boost failed: %s", status.getDescription().c_str());
        mPower.reset();
        return -1;
    }
    return 0;
}

QCameraPerfLock::~QCameraPerfLock() {
    lock_deinit();
}

void QCameraPerfLock::lock_init() {
    android::Mutex::Autolock lock(mLock);
    mEnabled = android::base::GetBoolProperty("persist.camera.perflock.enable", true);
    getPower();
}

void QCameraPerfLock::lock_deinit() {
    android::Mutex::Autolock lock(mLock);
    if (mDeadline) boost(Boost::CAMERA_LAUNCH, -1);
    if (mShot) boost(Boost::CAMERA_SHOT, -1);
    if (mStreaming) powerHintInternal(POWER_HINT_VIDEO_ENCODE, false);
    mDeadline = 0;
    mShot = false;
    mPower.reset();
}

int32_t QCameraPerfLock::lock_acq_timed(int32_t timer_val) {
    android::Mutex::Autolock lock(mLock);
    const auto now = systemTime();
    const int64_t pending = std::max<int64_t>(0, ns2ms(mDeadline - now));
    const int32_t duration = std::min<int64_t>(10000, std::max(1, timer_val) + pending);
    const int32_t status = boost(Boost::CAMERA_LAUNCH, duration);
    if (status == 0) mDeadline = now + ms2ns(duration);
    return status;
}

bool QCameraPerfLock::isTimerReset() {
    android::Mutex::Autolock lock(mLock);
    return mDeadline != 0 && systemTime() >= mDeadline;
}

int32_t QCameraPerfLock::lock_rel_timed() {
    android::Mutex::Autolock lock(mLock);
    if (!mDeadline) return 0;
    mDeadline = 0;
    return boost(Boost::CAMERA_LAUNCH, -1);
}

int32_t QCameraPerfLock::lock_acq() {
    android::Mutex::Autolock lock(mLock);
    const int32_t status = boost(Boost::CAMERA_SHOT, 1000);
    mShot = status == 0;
    return status;
}

int32_t QCameraPerfLock::lock_rel() {
    android::Mutex::Autolock lock(mLock);
    if (!mShot) return 0;
    mShot = false;
    return boost(Boost::CAMERA_SHOT, -1);
}

void QCameraPerfLock::powerHintInternal(power_hint_t hint, bool enable) {
    if (hint != POWER_HINT_VIDEO_ENCODE || !mEnabled || !getPower()) return;
    const auto status = mPower->setMode(Mode::CAMERA_STREAMING_MID, enable);
    if (status.isOk()) {
        mStreaming = enable;
    } else {
        ALOGW("Camera streaming hint failed: %s", status.getDescription().c_str());
        mPower.reset();
    }
}

void QCameraPerfLock::powerHint(power_hint_t hint, bool enable) {
    android::Mutex::Autolock lock(mLock);
    powerHintInternal(hint, enable);
}

} // namespace qcamera
