-- WoW Forever 1.60.1 deletion regression: GUID path, cursor rollback, combat pause.
-- Simulates one protected deletion per physical click; not an in-game API test.
local BC = {}
local time, combat, cursor, hardwareClicks, deleteCalls, popupCalls = 0, false, nil, 0, 0, 0
local inventory = {}
local byID = {}
local messages = {}
local function put(slot,id,quality,count,vendor,quest)
    inventory[slot]={id=id,quality=quality,count=count,vendor=vendor,quest=quest,
        name='Example'..id, guid='Item-'..id..'-'..slot}
    byID[id]=inventory[slot]
end
local function apiLink(i) return '|Hitem:'..i.id..':0|h['..i.name..']|h' end
function CreateFrame() return {RegisterEvent=function()end,SetScript=function()end} end
function GetTime() return time end
function InCombatLockdown() return combat end
function GetCursorInfo() if cursor then return 'item',cursor.id end end
function DeleteCursorItem() return nil end
function GetItemInfo() return nil end
ItemLocation={}
function ItemLocation:CreateFromBagAndSlot(bag,slot)
    return {bag=bag,slot=slot}
end
C_Container={}
function C_Container.GetContainerNumSlots(bag) return bag==0 and 8 or 0 end
function C_Container.GetContainerNumFreeSlots(bag)
    if bag ~= 0 then return 0 end
    local slots=8
    for _ in pairs(inventory) do slots=slots-1 end
    return slots
end
function C_Container.GetContainerItemInfo(bag,slot)
    local i=bag==0 and inventory[slot]
    if not i then return nil end
    return {iconFileID=135001,stackCount=i.count,isLocked=false,quality=i.quality,hyperlink=apiLink(i)}
end
function C_Container.GetContainerItemLink(bag,slot)
    local i=bag==0 and inventory[slot]
    return i and apiLink(i)
end
function C_Container.GetContainerItemID(bag,slot)
    local i=bag==0 and inventory[slot]
    return i and i.id
end
function C_Container.GetContainerItemQuestInfo(bag,slot)
    local i=bag==0 and inventory[slot]
    return {isQuestItem=i and i.quest or false}
end
function C_Container.PickupContainerItem(bag,slot)
    if cursor then inventory[slot]=cursor;cursor=nil
    else cursor=inventory[slot];inventory[slot]=nil end
end
C_Item={}
function C_Item.GetItemInfo(link)
    local id=tonumber(tostring(link):match('item:(%d+)'))
    local i=byID[id]
    if not i then return nil end
    return i.name,apiLink(i),i.quality,1,1,'Misc','','',nil,135001,i.vendor,i.quest and 12 or 15
end
function C_Item.GetItemInfoInstant(link)
    local id=tonumber(tostring(link):match('item:(%d+)'))
    local i=byID[id]
    return id, 'Misc', '', '', 135001, i.quest and 12 or 15
end
function C_Item.GetItemGUID(location)
    local i=inventory[location.slot]
    return i and i.guid
end
function C_Item.DeleteItem(guid)
    deleteCalls=deleteCalls+1
    assert(hardwareClicks>0,'GUID deletion must be called from physical click test')
    for slot,i in pairs(inventory) do
        if i.guid==guid then inventory[slot]=nil;return end
    end
    error('cannot find requested GUID')
end
StaticPopupDialogs=setmetatable({}, {__newindex=function() error('Blizzard popup registry modified') end})
function StaticPopup_Show() popupCalls=popupCalls+1;error('native popup unexpectedly used') end
DEFAULT_CHAT_FRAME={AddMessage=function(_,msg) messages[#messages+1]=msg end}
SlashCmdList={}
assert(loadfile('Core.lua'))('BagCleaner', BC)
BC:InitDB()
assert(BC.db.confirmDelete == false and BC.db.protectWhite == false,
    'defaults allow explicit single-click cleanup of ordinary grey and white items')
put(1,5001,0,1,10)
put(2,5002,1,1,1)
put(3,5003,0,3,2) -- total 6
put(4,5004,0,1,900)
put(5,5005,0,1,0)
put(6,5006,1,1,2,true)
BC:Cleanup(3,false,true)
assert(BC.job and #BC.job.items==3 and not BC.pending,'3 stacks queued without extra popup')
assert(BC.job.items[1].id==5002 and BC.job.items[2].id==5003 and BC.job.items[3].id==5001,
    'cheapest three whole stacks selected, including ordinary white items')
local function click()
    hardwareClicks=hardwareClicks+1
    BC:HardwareDeleteNext()
end
click()
assert(inventory[2]==nil and inventory[1] and inventory[3], 'first click deletes only cheapest item')
assert(cursor==nil and deleteCalls==1, 'GUID delete never picks item onto cursor')
click() -- Progress is detected synchronously on the next click.
assert(inventory[3]==nil and inventory[1], 'second click deletes second stack')
click()
assert(inventory[1]==nil and inventory[4] and inventory[5] and inventory[6],
    'third click deletes final eligible stack and preserves other items')
assert(cursor==nil and deleteCalls==3 and popupCalls==0,'three clicks; no cursor or extra popups')
time=time+0.2;BC:JobTick()
assert(not BC.job,'job completes after inventory verification')
print('PASS: GUID deletion prioritizes cheapest three stacks, one per real click without cursor or popup')

-- If the API reports success without changing the inventory, don't mark deletion as complete.
put(1,5201,0,1,1)
local originalDelete=C_Item.DeleteItem
C_Item.DeleteItem=function() deleteCalls=deleteCalls+1 end
BC:Cleanup(1,false,true)
click()
assert(inventory[1] and BC.job and BC.job.waiting,'a no-op is not counted as deletion')
time=time+4;BC:JobTick()
assert(not BC.job and inventory[1] and cursor==nil,'blocked GUID deletion times out safely')
C_Item.DeleteItem=originalDelete
print('PASS: silent GUID deletion failure leaves item untouched and safely stops queue')

-- When GUID deletion isn't available, a *silently blocked* DeleteCursorItem
-- must not leave the picked-up item in the player's hand.
C_Item.DeleteItem=nil
put(1,5301,0,1,1)
BC:Cleanup(1,false,true)
click()
assert(not BC.job and inventory[1] and inventory[1].id==5301 and cursor==nil,
    'silently blocked cursor delete returns item to original bag slot')
assert(popupCalls==0, 'Blizzard popup registry never used')
print('PASS: blocked legacy DeleteCursorItem restores item; no false success')

-- Combat may prepare a selection, but may not delete. Continue manually afterward.
C_Item.DeleteItem=originalDelete
put(1,5401,0,1,1)
combat=true
BC:Cleanup(1,false,true)
assert(BC.job,'selection can be prepared during combat')
click()
assert(inventory[1] and BC.job and cursor==nil,'combat pauses deletion without losing selection')
combat=false
click()
assert(inventory[1]==nil,'next click outside combat deletes queued item')
time=time+0.2;BC:JobTick()
assert(not BC.job,'job completes after combat')
print('PASS: combat pauses instead of cancelling selected cleanup')
