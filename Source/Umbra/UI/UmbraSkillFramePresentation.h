#pragma once
#include "CoreMinimal.h"

namespace UmbraSkillFrame
{
    UMBRA_API FString CooldownText(float Remaining);
    UMBRA_API float ToggleBrightness(double Seconds);
    /** Unit square perimeter, clockwise screen coordinates traversed counterclockwise from top center. */
    UMBRA_API TArray<FVector2f> RemainingPerimeter(float Remaining);
}
