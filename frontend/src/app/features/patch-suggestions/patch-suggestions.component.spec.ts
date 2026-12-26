import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PatchSuggestionsComponent } from './patch-suggestions.component';

describe('PatchSuggestionsComponent', () => {
  let component: PatchSuggestionsComponent;
  let fixture: ComponentFixture<PatchSuggestionsComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [PatchSuggestionsComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(PatchSuggestionsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
