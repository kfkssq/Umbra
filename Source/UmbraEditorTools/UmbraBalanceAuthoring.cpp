#include "UmbraSkillEditorLibrary.h"
#include "Engine/CurveTable.h"

bool UUmbraSkillEditorLibrary::FillBalanceCurveTable(UCurveTable* Table, const FString& CSV)
{
    if (!Table) return false;
    Table->Modify();
    const auto Errors = Table->CreateTableFromCSVString(CSV, RCIM_Linear);
    for (const auto& Error : Errors) UE_LOG(LogTemp, Error, TEXT("Balance curve import: %s"), *Error);
    if (!Errors.IsEmpty()) return false;
    Table->MarkPackageDirty();
    return true;
}
