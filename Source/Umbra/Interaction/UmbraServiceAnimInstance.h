#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "UmbraServiceAnimInstance.generated.h"

/** Local service presentation: relaxed idle blended with a non-displacing turn pose. */
UCLASS(Transient)
class UMBRA_API UUmbraServiceAnimInstance : public UAnimInstance
{
    GENERATED_BODY()
protected:
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
    virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* Proxy) override;
};
