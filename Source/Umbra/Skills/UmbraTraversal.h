#pragma once
#include "CoreMinimal.h"
class ACharacter;
class UUmbraSweepDefinition;

namespace UmbraTraversal
{
    /** Same capsule and collision as movement; presentation cutaways never authorize traversal. */
    UMBRA_API bool ResolveLeapArc(ACharacter* Character, const UUmbraSweepDefinition* Definition, const FVector& End, float& HeightScale);
    UMBRA_API bool ResolveVerticalClearance(ACharacter* Character, const FVector& Base, float DesiredHeight, float& Height);
    UMBRA_API FVector ResolveDashEnd(ACharacter* Character, const FVector& Direction, float Distance);
}
