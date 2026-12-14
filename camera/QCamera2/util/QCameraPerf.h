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

#pragma once

#include <aidl/android/hardware/power/IPower.h>
#include <hardware/power.h>
#include <utils/Mutex.h>
#include <utils/Timers.h>

#include <memory>

namespace qcamera {

class QCameraPerfLock {
public:
    QCameraPerfLock() = default;
    ~QCameraPerfLock();

    void lock_init();
    void lock_deinit();
    int32_t lock_rel();
    int32_t lock_acq();
    int32_t lock_acq_timed(int32_t timer_val);
    int32_t lock_rel_timed();
    bool isTimerReset();
    void powerHintInternal(power_hint_t hint, bool enable);
    void powerHint(power_hint_t hint, bool enable);

private:
    std::shared_ptr<aidl::android::hardware::power::IPower> getPower();
    int32_t boost(aidl::android::hardware::power::Boost type, int32_t duration);

    android::Mutex mLock;
    std::shared_ptr<aidl::android::hardware::power::IPower> mPower;
    nsecs_t mDeadline = 0;
    bool mEnabled = true;
    bool mShot = false;
    bool mStreaming = false;
};

} // namespace qcamera
