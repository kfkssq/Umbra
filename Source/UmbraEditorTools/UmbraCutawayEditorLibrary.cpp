#include "UmbraCutawayEditorLibrary.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionSetMaterialAttributes.h"

bool UUmbraCutawayEditorLibrary::ConnectSampleOpacityMask(UMaterial* Material, UMaterialExpression* Mask)
{
    if (!Material || !Mask || Mask->GetOuter()!=Material || !Material->GetPathName().StartsWith(TEXT("/Game/Camera/DungeonCutawaySample/"))) return false;
    auto* Data=Material->GetEditorOnlyData();
    if (!Data || !Data->MaterialAttributes.Expression) return false;
    auto* Set=NewObject<UMaterialExpressionSetMaterialAttributes>(Material);
    Set->Material=Material;
    Set->GetInput(0)->Connect(Data->MaterialAttributes.OutputIndex,Data->MaterialAttributes.Expression);
    if (!Set->ConnectInputAttribute(MP_OpacityMask,Mask)) return false;
    Material->GetExpressionCollection().AddExpression(Set);
    Data->MaterialAttributes.Connect(0,Set);
    Material->MarkPackageDirty();
    return true;
}
